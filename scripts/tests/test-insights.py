"""WS10a engine test: python3 scripts/tests/test-insights.py [--keep]

Copies the repo's scripts/, content/ and site/ to a throwaway folder and builds twice there:
1. with no approved articles -> no /insights/, no nav link, sitemap unchanged;
2. with the fixtures in scripts/tests/insights-fixtures -> index, 2 articles, feed, JSON-LD, nav, sitemap, CSP.
The real site/ is never touched. --keep prints the folder and keeps it (for screenshots).
"""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "scripts/tests/insights-fixtures"
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def build(tmp, insights_dir):
    env = dict(os.environ, AOE_INSIGHTS_DIR=str(insights_dir))
    r = subprocess.run([sys.executable, str(tmp / "scripts/build-pages.py")], env=env, capture_output=True, text=True)
    check(r.returncode == 0, f"build exits 0 ({r.stderr.strip()[-200:]})")


def main():
    keep = "--keep" in sys.argv
    tmp = Path(tempfile.mkdtemp(prefix="aoe-insights-"))
    for d in ("scripts", "content", "site"):
        shutil.copytree(ROOT / d, tmp / d)
    site = tmp / "site"

    # 1. Nothing approved
    empty = tmp / "empty"; empty.mkdir()
    shutil.copy(FIX / "test-draft.md", empty)
    build(tmp, empty)
    check(not (site / "insights").exists(), "no approved article -> no site/insights/")
    check("No news posted yet" in (site / "news/index.html").read_text(), "no approved article -> News says no news yet")
    check("noindex" in (site / "news/index.html").read_text(), "no approved article -> News is noindex")
    check("/insights/" not in (site / "index.html").read_text(), "no Insights nav link on Home")
    check('href="/news/"' in (site / "about/index.html").read_text(), "News nav link on inner pages")
    check("/news/" not in (site / "sitemap.xml").read_text(), "no approved article -> sitemap unchanged")

    # 2. Fixtures
    build(tmp, FIX)
    ins = site / "news"
    check(not (site / "insights").exists(), "nothing built under /insights/ any more")
    check((ins / "index.html").exists(), "index built")
    check((ins / "test-article-one/index.html").exists() and (ins / "test-article-two/index.html").exists(), "2 approved articles built")
    check(not (ins / "test-draft").exists(), "draft not built")
    check(not (ins / "test-future").exists(), "future-dated approved article not built yet")
    idx = (ins / "index.html").read_text()
    check(idx.index("test-article-two") < idx.index("test-article-one"), "index lists newest first")
    for page in ["index.html", "about/index.html", "news/index.html", "news/test-article-one/index.html"]:
        t = (site / page).read_text()
        check('href="/news/"' in t and 'href="/insights/"' not in t, f"nav has News, no Insights, on {page}")
    art = (ins / "test-article-one/index.html").read_text()
    check('src="/assets/atis/drums-mirus300.webp"' in art and "<figure" in art, "article renders its Image: figure")
    check('aria-current="true"' in art and 'href="/news/" aria-current="true"' in art, "article page marks News as current section")
    check('<meta property="og:type" content="article">' in art, "article og:type")
    check('<a href="/contact/">a link</a>' in art and "](/contact/)" not in art, "markdown link renders as a link")
    check('<a href="https://www.hse.gov.uk/msd/">https://www.hse.gov.uk/msd/</a>' in art, "bare source URL renders as a link")
    check('<link rel="canonical" href="https://www.aoeengineering.com/news/test-article-one/">' in art, "article canonical")
    ld = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', art, re.S)]
    graph = ld[0]["@graph"] if ld else []
    types = {g["@type"] for g in graph}
    check({"Article", "BreadcrumbList", "Organization"} <= types, f"article JSON-LD types {sorted(types)}")
    a = next((g for g in graph if g["@type"] == "Article"), {})
    check(a.get("headline") == "Test article one" and a.get("datePublished") == "2026-11-10", "Article headline/date")
    crumbs = next((g for g in graph if g["@type"] == "BreadcrumbList"), {}).get("itemListElement", [])
    check([c["name"] for c in crumbs] == ["Home", "News", "Test article one"], "breadcrumb Home > News > article")
    check("<h2" in art and "<table>" in art and "tick-list" in art and "<strong>bold</strong>" in art, "body renders h2, list, table, bold")
    feed = ET.parse(ins / "feed.xml").getroot()
    items = feed.findall("./channel/item")
    check(len(items) == 2 and items[0].find("link").text.endswith("/test-article-two/"), "RSS valid XML, 2 items, newest first")
    sm = (site / "sitemap.xml").read_text()
    check(sm.count("/news/") == 3 and "<lastmod>2026-11-15</lastmod>" in sm, "sitemap has index + 2 articles, lastmod uses updated")
    ET.fromstring(sm)
    r = subprocess.run([sys.executable, str(tmp / "scripts/csp.py"), "--check"], capture_output=True, text=True)
    check(r.returncode == 0, "CSP --check passes with News pages")
    check(not any("style=" in p.read_text() for p in ins.rglob("*.html")), "no inline style attributes")

    # 3. Back to none: output removed again
    build(tmp, empty)
    check("No news posted yet" in (site / "news/index.html").read_text() and not (site / "news/test-article-one").exists(), "withdrawing the last article returns News to empty")
    build(tmp, FIX)  # leave the fixture build in place for screenshots

    if keep:
        print("kept:", tmp)
    else:
        shutil.rmtree(tmp)
    print(f"\n{'FAIL' if fails else 'PASS'}: {len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
