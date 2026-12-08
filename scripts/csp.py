"""Content-Security-Policy for site/_headers (T1.4b).

Hashes every executable inline <script> and every inline <style> in site/**/*.html
and writes one CSP line into the `/*` block of site/_headers.

  python3 scripts/csp.py           # rewrite the CSP line (build-pages.py runs this at the end)
  python3 scripts/csp.py --check   # exit 1 if _headers doesn't match the current pages

Any change to an inline script or the inlined CSS changes its hash, so rebuild (or run this)
after editing them, or the browser will block the old-hash block. JSON-LD blocks are data,
not executed, so they need no hash. No dependencies.
"""
from pathlib import Path
import base64
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
HEADERS = SITE / "_headers"
DATA_TYPES = {"application/ld+json", "application/json"}


def sha(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def collect():
    scripts, styles = set(), set()
    for page in sorted(SITE.rglob("*.html")):
        doc = page.open(encoding="utf-8", newline="").read()  # hash the bytes as served (no CRLF folding)
        for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", doc, re.S):
            if re.search(r"(?:^|\s)src\s*=", attrs):
                continue
            kind = re.search(r'(?:^|\s)type\s*=\s*["\']?([^"\'\s>]+)', attrs)
            if kind and kind.group(1) in DATA_TYPES:
                continue
            scripts.add(sha(body))
        for body in re.findall(r"<style[^>]*>(.*?)</style>", doc, re.S):
            styles.add(sha(body))
        if re.search(r"<[a-zA-Z][^>]*\s(?:style|on[a-z]+)\s*=", doc):
            sys.exit(f"csp.py: {page.relative_to(ROOT)} has an inline style= or on*= attribute; move it to CSS/JS")
    return sorted(scripts), sorted(styles)


def policy():
    scripts, styles = collect()
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(scripts),
        "style-src 'self' " + " ".join(styles),
        "img-src 'self'",
        "font-src 'self'",
        "media-src 'self'",
        "connect-src 'self'",
        "manifest-src 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "base-uri 'self'",
        "object-src 'none'",
        "upgrade-insecure-requests",
    ])


def render(current):
    line = "  Content-Security-Policy: " + policy()
    lines = [l for l in current.splitlines() if not l.strip().startswith("Content-Security-Policy:")]
    out, inserted = [], False
    for l in lines:
        out.append(l)
        if l.strip() == "/*" and not inserted:
            out.append(line)
            inserted = True
    if not inserted:
        sys.exit("csp.py: no `/*` block in site/_headers")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    current = HEADERS.read_text(encoding="utf-8")
    wanted = render(current)
    if "--check" in sys.argv:
        if current != wanted:
            sys.exit("csp.py --check: site/_headers CSP is out of date; run python3 scripts/csp.py")
        print("csp.py --check: CSP matches the pages")
    else:
        HEADERS.write_text(wanted, encoding="utf-8")
        print("csp.py: CSP written to site/_headers")
