"""Merge Xi'an government mirrors for review, without losing their URLs."""

import csv
import re
from urllib.parse import urlsplit

from .report import LABELS, payload, write_report


def group_key(record):
    # Municipal and department sites share CMS article numbers, but district
    # forwarding notices with their own numbers often have different deadlines.
    number = re.search(r"/(\d{12,24})\.html$", urlsplit(record["url"]).path)
    if not number:
        return record["url"]
    return number[1], re.sub(r"\s+", "", record["title"])


def xian_payload(state, health, instant):
    report = payload(state, health, instant)
    report["report_type"] = "xian-policy-daily"
    report["report_url"] = f"daily/{report['date']}.html"
    records = report["policies"]
    groups = {}
    for item in records:
        groups.setdefault(group_key(item), []).append(item)
    result = []
    for mirrors in groups.values():
        # Prefer a fresh department document to a municipal mirror.
        item = max(mirrors, key=lambda r: (
            r["last_checked_at"], urlsplit(r["url"]).hostname != "www.xa.gov.cn"
        ))
        item["mirrors"] = [{"url": r["url"], "source_name": r["source_name"]} for r in mirrors if r is not item]
        item["first_seen_at"] = min(r["first_seen_at"] for r in mirrors)
        item["changes"] = [kind for kind in LABELS if any(kind in r["changes"] for r in mirrors)]
        if item["first_seen_at"][:10] < report["date"]:
            item["changes"] = [k for k in item["changes"] if k == "updated"]
        elif "baseline" in item["changes"] and "discovered" in item["changes"]:
            item["changes"].remove("discovered")
        item["review_status"] = "待人工复核"
        item["checked_this_run"] = item["last_checked_at"] == report["generated_at"]
        item["attachment_status"] = "linked_not_read" if item["attachments"] else "none_detected"
        result.append(item)
    result.sort(key=lambda r: (r["published_date"] or "", r["title"]), reverse=True)
    report["policies"] = result
    counts = report["counts"]
    for kind in LABELS:
        counts[kind] = sum(kind in r["changes"] for r in result)
    counts.update(
        total=len(result), mirrors=len(records) - len(result),
        checked_this_run=sum(r["checked_this_run"] for r in result),
        urgent=sum(r["deadline"]["status"] in {"7天内截止", "今日截止，时点需核实"} for r in result),
        pending=sum(s["pending"] for s in health),
    )
    report["coverage"] = (
        f"本次读到 {counts['checked_this_run']} 条，累计合并 {counts['mirrors']} 条转载，"
        f"另有 {counts['pending']} 个链接排队。仅覆盖列明栏目，历史建档和本次收录均不代表今日发布。"
        "以下为机器筛选线索，均待人工复核。"
    )
    return report


def export(state, health, instant, output):
    report = xian_payload(state, health, instant)
    write_report(report, output)
    with (output / "review.csv").open("w", newline="", encoding="utf-8-sig") as f:
        rows = csv.writer(f)
        rows.writerow(["标题", "发布栏目", "发布日期", "类别", "企业截止日期", "截止状态", "日期依据",
                       "本次读取", "最近核对", "复核状态", "原文", "其他出处", "附件链接"])
        for item in report["policies"]:
            d = item["deadline"]
            values = [item["title"], item["source_name"], item["published_date"], item["category"],
                      d["date"], d["status"], d["evidence"], "是" if item["checked_this_run"] else "否",
                      item["last_checked_at"], item["review_status"], item["url"],
                      "\n".join(m["url"] for m in item["mirrors"]),
                      "\n".join(a["url"] for a in item["attachments"])]
            rows.writerow("'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                          for v in values)
    return report
