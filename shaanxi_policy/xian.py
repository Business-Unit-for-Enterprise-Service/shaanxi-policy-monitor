"""Standalone Xi'an collection, with a separate state and review export."""

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from industry_monitor_core.web import LOCAL_TZ

from .collect import USER_AGENT, collect, empty_state
from .http import PolicyClient
from .xian_report import export


def sources(pages):
    items = json.loads(Path("config/xian.json").read_text(encoding="utf-8"))
    seen = set()
    for source in items:
        url = urlsplit(source["url"])
        if (not re.fullmatch(r"https://[a-z0-9-]+\.xa\.gov\.cn/(?:[a-z0-9]+/)+1\.html", source["url"])
                or source["id"] in seen):
            raise ValueError(f"Invalid Xi'an column: {source['id']}")
        seen.add(source["id"])
        source.update(
            region="西安市", xian=True, allowed_hosts=[url.hostname], pages=pages,
            body_selector="#article",
            article_pattern=re.escape(url.path[:-6]) + r"\d{12,24}\.html",
        )
        source.setdefault("enabled", True)
        source.setdefault("link_selector", "article.card h3.title a[href]")
    return items


def connection_failures(health):
    errors = ("Network/TLS failure: ConnectTimeout", "Network/TLS failure: ConnectionError")
    return {s["id"] for s in health if s["status"] == "failed" and s["message"].endswith(errors)}


def collect_city(registry, previous, instant, budget, client_factory=PolicyClient, *, resume=None):
    """Keep each origin on one bounded client, including all its columns."""
    keep = {}
    if resume is not None:
        if (resume["report_type"] != "xian-policy-daily"
                or resume["generated_at"] != previous["updated_at"]
                or resume["generated_at"] != instant.isoformat(timespec="seconds")
                or {s["id"] for s in resume["sources"]} != {s["id"] for s in registry}):
            raise ValueError("补采报告与西安台账或栏目不匹配")
        retry = connection_failures(resume["sources"])
        keep = {s["id"]: s for s in resume["sources"] if s["id"] not in retry}
    groups = {}
    for source in registry:
        groups.setdefault(source["allowed_hosts"][0], []).append(source)

    def run(columns):
        client = client_factory(delay=2, timeout=15, user_agent=USER_AGENT)
        ids = {s["id"] for s in columns}
        part = empty_state()
        for k in ("sources", "queue"):
            part[k] = {i: v for i, v in previous[k].items() if i in ids}
        part["records"] = {u: r for u, r in previous["records"].items() if r["source_id"] in ids}
        part["events"] = [e for e in previous["events"] if e["url"] in part["records"]]
        reports = []
        for column in columns:
            if column["id"] in keep:
                reports.append(keep[column["id"]])
                continue
            part, rows = collect([column], part, instant, budget=budget, client=client)
            row = rows[0]
            reports.append(row)
            print(row["id"], row["status"], row["checked"], row["pending"], row["message"], flush=True)
        return part, reports

    state = empty_state()
    health = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for part, rows in pool.map(run, groups.values()):
            for k in ("sources", "queue", "records"):
                state[k].update(part[k])
            state["events"].extend(part["events"])
            health.extend(rows)
    state.update(scope="xian", updated_at=instant.isoformat(timespec="seconds"))
    return state, health


def main():
    parser = argparse.ArgumentParser(description="西安涉企政策采集与待复核清单")
    parser.add_argument("--pages", type=int, default=2, choices=range(1, 6))
    parser.add_argument("--budget", type=int, default=20, choices=range(1, 31))
    parser.add_argument("--state", type=Path, default=Path("data/xian/state.json"))
    parser.add_argument("--output", type=Path, default=Path("site/xian"))
    parser.add_argument("--retry-from", type=Path, help="沿用本轮首次采集结果，只补采连接失败的栏目")
    args = parser.parse_args()
    registry = sources(args.pages)
    previous = empty_state()
    if args.state.exists():
        previous = json.loads(args.state.read_text(encoding="utf-8"))
        if previous.get("schema_version") != 1 or previous.get("scope") != "xian":
            parser.error("请指定西安专用状态文件，不能使用全省状态文件。")
    instant = datetime.now(LOCAL_TZ)
    resume = None
    if args.retry_from:
        resume = json.loads(args.retry_from.read_text(encoding="utf-8"))
        # Both attempts are one report. Keep its original start and event date.
        instant = datetime.fromisoformat(resume["generated_at"])
    state, health = collect_city(registry, previous, instant, args.budget, resume=resume)
    args.state.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.state.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(args.state)
    report = export(state, health, instant, args.output)
    print(json.dumps(report["counts"], ensure_ascii=False))
    if all(s["status"] in {"disabled", "failed"} for s in health):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
