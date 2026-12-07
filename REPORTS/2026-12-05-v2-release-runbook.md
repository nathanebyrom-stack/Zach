# AOE v2 release runbook (Leo, finish push, Sat 5 Dec 2026)

How to turn Nathan's decision-pack answers into the release build, then release. Pack: project file
`claude/aoe/v2/DECISION-PACK-selector-themes-2026-12-05.md`. Never merge to main or touch Netlify/DNS without Nathan.

## 1. Flags in `scripts/build-pages.py` (one line each)

| Nathan's answer | Set | Also |
|---|---|---|
| T1 = A (Dark/Light) | `THEMES = "preview"` | privacy THEMES block shows automatically |
| T1 = B (Dark only) | `THEMES = "off"` | no switch, no theme storage line |
| T2 = A (Starlight at launch) | `STARLIGHT = "preview"` | privacy line says "dark, light or Starlight" |
| T2 = B or C (hold/drop Starlight) | `STARLIGHT = "off"` | phones cycle Dark ↔ Light |
| S1 = A (release selector) + N8e signer + R5 | `SELECTOR = "release"` and create `content/selector/SIGNOFF.md` with `approved_by: Nathan, <date>` and `signer: <engineer>` on their own lines | build refuses without it; adds sitemap entry, removes noindex, adds the /manipulators/ link |
| S1 = B (later) | `SELECTOR = "off"` | removes page, prefill note, prefill script and privacy selector line |
| Uploads released (Nathan + Remmi) | `UPLOADS = "preview"` | rewrite the interim photo sentence in `content/pages/contact.md` (Zach, Edie); Quinn tests each file type + oversize on the preview |
| Analytics tool chosen | `ANALYTICS = "on"` only after the tool is built in and every [TOOL NAME]/[RETENTION]/[KEY]/IP placeholder in privacy.md is filled | build refuses while placeholders remain |
| Dave confirms the Netlify transfer safeguard | `TRANSFERS = "on"` after replacing `[CONFIRM SAFEGUARD]` in privacy.md | build refuses while the placeholder remains |
| Release day | `PRIVACY_UPDATED = "<d Month yyyy>"` | `--release` refuses a "draft" date. Remove the hidden DRAFT line from privacy.md once Remmi's [CONFIRM]s close |

Selector rule answers (R1–R11, N8a–d) change `content/selector/RULES-WS9b.md`, `selector-data.json` and the engine tests: Zach + loop, Edie, Quinn.

## 2. Checks
1. `bash scripts/release-check.sh --release` → PASS (cloud half).
2. Browser pass on the deploy preview (Chrome session, see project file `claude/aoe/v2/WS12-BROWSER-PASS.md`) → Quinn PASS.
3. Edie: any words changed since her last filed review.
4. Jen sign-off → Nathan approves → Nathan merges PR #9 (or tells who may) → Nathan sets www as primary in Netlify (T1.2) → Nathan's live form send-test (T1.3) → Search Console sitemap (Tue 15 Dec session).
