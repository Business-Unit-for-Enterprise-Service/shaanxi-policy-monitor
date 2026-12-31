import csv
from datetime import datetime, timedelta

import pytest
from bs4 import BeautifulSoup
from industry_monitor_core.web import FetchError, LOCAL_TZ, Page

from shaanxi_policy.collect import collect, empty_state
from shaanxi_policy.extract import category, extract, listing_links, relevant
from shaanxi_policy.xian import collect_city, sources
from shaanxi_policy.xian_report import export, xian_payload

NOW = datetime(2026, 12, 31, 10, tzinfo=LOCAL_TZ)
MARKET = next(s for s in sources(2) if s["id"] == "xian-market")
BASE = MARKET["url"].rsplit("/", 1)[0]
TITLE = "关于组织申报知识产权转化运用奖补项目的通知"


def page(url, html):
    return Page(url, 200, "text/html", html.encode())


class City:
    def __init__(self):
        self.calls = []
        self.blocked = set()

    def fetch(self, url, source):
        self.calls.append(url)
        if url in self.blocked:
            raise FetchError("HTTP 403")
        if url in (BASE + "/1.html", BASE + "/2.html"):
            n = url[-6]
            return page(url, f'''<article class="card"><h3 class="title">
                <a href="213384979335149977{n}.html">{TITLE}</a>
                <a href="213384979335149978{n}.html">技术服务采购通知</a>
                </h3></article><a href="2.html">下一页</a>''')
        return page(url, f'''<meta name="ArticleTitle" content="{TITLE}">
                         <meta name="PubDate" content="2026-12-20">
                         <div id="article"><p>申报单位须于2027年1月3日前提交完整材料。</p>
                         <p>对符合条件的企业提供知识产权转化运用奖补支持，请查阅附件。</p>
                         <a href="/doc/sample.pdf">申报指南</a></div>''')


def test_backfill_and_failed_refresh_are_not_today_discoveries(tmp_path):
    city = City()
    first, _ = collect([{**MARKET, "pages": 1}], empty_state(), NOW, client=city)
    tomorrow = NOW + timedelta(days=1)
    state, health = collect([MARKET], first, tomorrow, client=city)
    report = export(state, health, tomorrow, tmp_path)
    assert report["counts"]["baseline"] == 1 and report["counts"]["discovered"] == 0
    assert report["counts"]["total"] == 2
    assert all(p["attachment_status"] == "linked_not_read" for p in report["policies"])
    assert len(BeautifulSoup((tmp_path / "index.html").read_bytes(), "html.parser").select("article")) == 2
    with (tmp_path / "review.csv").open(encoding="utf-8-sig") as f:
        assert len(list(csv.DictReader(f))) == 2
    assert "content_hash" not in (tmp_path / "latest.json").read_text(encoding="utf-8")
    city.blocked.add(MARKET["url"])
    late = tomorrow + timedelta(days=1)
    old, health = collect([MARKET], state, late, client=city)
    stale = xian_payload(old, health, late)
    assert stale["counts"]["failed"] == 1
    assert stale["counts"]["total"] == 2 and stale["counts"]["checked_this_run"] == 0


def test_block_on_later_page_preserves_first_page_queue():
    city = City()
    city.blocked.add(BASE + "/2.html")
    state, health = collect([MARKET], empty_state(), NOW, client=city)
    assert health[0]["status"] == "partial" and health[0]["pending"] == 1
    assert city.calls == [MARKET["url"], BASE + "/2.html"]
    assert not state["sources"][MARKET["id"]].get("last_success_at")


def test_mirrors_are_grouped_but_district_forward_with_new_number_remains():
    state, health = collect([MARKET], empty_state(), NOW, client=City())
    item = next(iter(state["records"].values()))
    other = item["url"].replace(BASE, "https://www.xa.gov.cn/gk/czzj/zxzjgl")
    state["records"][other] = {**item, "url": other, "source_id": "xian-gov-funds"}
    report = xian_payload(state, health, NOW)
    assert report["counts"]["mirrors"] == 1
    assert report["counts"]["total"] == report["counts"]["baseline"] == 2
    assert [m["url"] for p in report["policies"] for m in p["mirrors"]] == [other]


def test_attachment_only_requires_an_official_link_and_never_sets_a_date():
    html = f'''<meta name="ArticleTitle" content="{TITLE}">
               <div id="article"><p><a href="/files/notice.pdf">申报截止2027年1月3日</a></p></div>'''
    doc = extract(page(BASE + "/1234567890123456789.html", html), MARKET)
    assert doc["content_status"] == "attachment_only"
    assert doc["dates"] == [] and doc["highlights"] == [] and len(doc["attachments"]) == 1
    with pytest.raises(FetchError):
        extract(page(MARKET["url"], html.replace("/files/", "https://other.example/")), MARKET)


def test_reviewed_directory_only_for_paging_and_articles():
    listing = City().fetch(MARKET["url"], MARKET)
    listing.payload = listing.payload.replace(b'href="2.html"', b'href="/outside/2.html"')
    links, following = listing_links(listing, MARKET)
    assert len(links) == 1 and following is None
    listing.x_robots = "nofollow"
    with pytest.raises(FetchError):
        listing_links(listing, MARKET)
    assert not relevant("公众聚集文化经营场所公示（某某科技有限公司）", MARKET)
    assert category("西安市科技计划项目验收管理办法") == "政策措施与解读"
    assert category("高新区拟推荐申报科技项目名单公示") == "结果公示与认定"


def test_host_partition_keeps_independent_queues_and_same_day_events():
    commerce = next(s for s in sources(2) if s["id"] == "xian-commerce")

    class Both(City):
        def fetch(self, url, source):
            doc = super().fetch(url.replace("xasswj.", "scjg."), source)
            doc.url = url
            return doc

    def factory(**kwargs):
        return Both()

    registry = [MARKET, commerce]
    partial, health = collect_city(registry, empty_state(), NOW, 1, factory)
    assert len(partial["records"]) == 2 and sum(r["pending"] for r in health) == 2
    state, _ = collect_city(registry, partial, NOW + timedelta(hours=1), 2, factory)
    assert len(state["records"]) == len(state["events"]) == 4
    assert not any(state["queue"].values())


def test_retry_only_unreachable_columns_and_preserve_original_success():
    registry = [MARKET, *(s for s in sources(2) if s["id"] in ("xian-finance", "xian-commerce"))]
    calls = []

    class Site(City):
        def __init__(self, **kwargs):
            super().__init__()

        def fetch(self, url, source):
            sid = source["id"]
            calls.append(sid)
            if sid == "xian-finance":
                raise FetchError("HTTP 403")
            if sid == "xian-commerce" and calls.count(sid) == 1:
                raise FetchError("Network/TLS failure: ConnectTimeout")
            page = super().fetch(url.replace("xasswj.", "scjg."), source)
            page.url = url
            return page

    first, health = collect_city(registry, empty_state(), NOW, 30, Site)
    report = xian_payload(first, health, NOW)
    assert report["counts"]["failed"] == 2
    n = len(calls)
    state, health = collect_city(registry, first, NOW, 30, Site, resume=report)
    assert set(calls[n:]) == {"xian-commerce"}
    assert state["records"].items() >= first["records"].items()
    counts = xian_payload(state, health, NOW)["counts"]
    assert counts["healthy"] == 2 and counts["failed"] == 1
    assert len(state["records"]) == 4
    assert counts["checked_this_run"] == counts["total"] == counts["mirrors"] == 2
    with pytest.raises(ValueError):
        collect_city(registry, first, NOW + timedelta(days=1), 30, Site, resume=report)
