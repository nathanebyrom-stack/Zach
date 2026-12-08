#!/usr/bin/env bash
# WS12 release check, cloud half (Leo's finish push, 5 Dec 2026). Run from the repo root:
#   bash scripts/release-check.sh            # staging/preview checks
#   bash scripts/release-check.sh --release  # also the release-only gates (flags set to Nathan's answers, date set)
# It does NOT replace the browser pass on the deploy preview (301s, headers, form submit, screen reader).
set -u
cd "$(dirname "$0")/.."
errf=$(mktemp); fail=0; release=0; [ "${1:-}" = "--release" ] && release=1
ok()  { echo "PASS  $1"; }
bad() { echo "FAIL  $1"; fail=1; }
flag() { python3 -c "import re,sys;s=open('scripts/build-pages.py').read();m=re.search(r'^$1 = \"(\\w+)\"',s,re.M);print(m.group(1) if m else 'missing')"; }

# 1. Clean tree, build idempotent
[ -z "$(git status --porcelain)" ] || bad "working tree not clean before the check"
python3 scripts/build-pages.py >/dev/null 2>"$errf" && ok "build runs" || { bad "build failed: $(tail -1 "$errf")"; }
[ -z "$(git status --porcelain)" ] && ok "build is idempotent (no diff after rebuild)" || bad "rebuild changed files: $(git status --porcelain | head -5 | tr '\n' ' ')"

# 2. CSP + tests
python3 scripts/csp.py --check >/dev/null && ok "csp.py --check" || bad "csp.py --check"
python3 scripts/tests/test-insights.py >/dev/null 2>&1 && ok "insights tests" || bad "insights tests"
node scripts/tests/test-selector.mjs >/dev/null 2>&1 && ok "selector tests" || bad "selector tests"

# 3. No mobile number (M-1, Nathan 30 Nov); the only phone allowed is the virtual landline 03330 540735 (D-01, Nathan 8 Dec)
grep -rIqE '07771|873177' site/ && bad "Dave's mobile found in site/" || ok "no mobile number in site/"
grep -rIoE 'href="tel:[^"]*"' site/ | grep -vq 'href="tel:+443330540735"' && bad "unapproved tel: link in site/" || ok "only the approved landline in tel: links"

# 4. Every _redirects target exists in site/
miss=""
while read -r from to code _; do
  case "$from" in ''|\#*) continue;; esac
  case "$to" in http*) continue;; esac
  t="site${to%/}"; [ -f "$t" ] || [ -f "$t/index.html" ] || [ "$to" = "/" ] || miss="$miss $from->$to"
done < site/_redirects
[ -z "$miss" ] && ok "all _redirects targets exist" || bad "missing redirect targets:$miss"

# 5. No placeholder or review text visible in built HTML (comments and scripts stripped)
ph=$(python3 - <<'PY'
import re,pathlib
hits=[]
for f in pathlib.Path("site").rglob("*.html"):
    t=f.read_text(encoding="utf-8")
    t=re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>","",t,flags=re.S)
    for m in re.findall(r"\[CONFIRM[^\]]*\]|\[TOOL NAME\]|\[DATE OF RELEASE\]|\[KEY NAME\]|\bTODO\b|\bTBC\b|Lorem ipsum",t):
        hits.append(f"{f}:{m}")
print("\n".join(hits[:10]))
PY
)
[ -z "$ph" ] && ok "no placeholders visible in site/" || bad "placeholders visible: $ph"

# 6. Unsourced figures the brief bans
grep -rqiE '20\+ years|£60 ?m' site/ && bad "banned figure (20+ years / £60M) in site/" || ok "no banned figures"

# 7. Flags (shown every run; enforced with --release)
for f in THEMES STARLIGHT SELECTOR UPLOADS ANALYTICS TRANSFERS; do echo "INFO  $f = $(flag $f)"; done
echo "INFO  PRIVACY_UPDATED = $(python3 -c "import re;print(re.search(r'^PRIVACY_UPDATED = \"(.*)\"',open('scripts/build-pages.py').read(),re.M).group(1))")"
if [ $release = 1 ]; then
  grep -q 'PRIVACY_UPDATED = "draft' scripts/build-pages.py && bad "release: set PRIVACY_UPDATED to the release date" || ok "release: privacy date set"
  grep -q 'DRAFT: standard UK GDPR template' content/pages/privacy.md && echo "WARN  release: privacy.md still has the hidden DRAFT line (Remmi: remove when the [CONFIRM]s close)"
  [ "$(flag SELECTOR)" = "preview" ] && echo "WARN  release: SELECTOR is on: Nathan's S1/N8e/R5 sign-off must be on file, and the nav link added"
  [ "$(flag UPLOADS)" = "preview" ] && echo "WARN  release: UPLOADS is on: Nathan's release + Quinn's preview upload test must be on file"
fi

echo; [ $fail = 0 ] && echo "RELEASE CHECK: PASS (cloud half; browser pass on the preview still needed)" || echo "RELEASE CHECK: FAIL"
exit $fail
