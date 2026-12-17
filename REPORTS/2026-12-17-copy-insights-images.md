# Copy report: insights images + news issue 1
Date: 2026-12-17
Branch: copy/insights-images
Status: READY FOR REVIEW (one builder fix needed, see below)

## Written
- what-is-a-pneumatic-manipulator: 4 image slots added (plates-mirus200, drums-mirus300, sacks-acer150, kegs-in-situ). Real ATIS photos already on the site; alt and caption come from content/image-captions.md (Red-checked 1 Dec). No copy changed.
- manual-handling-injury-statistics-2025-26 (news issue 1): new draft, about 830 words, one image slot (boxes-mirus200) plus a hero data graphic (file in project files, not in site/).

## Humanize pass
- Issue 1: yes, Dave Ogden profile; slop-gate 5/5. What-is article: unchanged copy, earlier passes stand.

## Claims and sources
- Issue 1: every figure in its Sources block (HSE 2026 statistics, published 19 Nov 2026), checked 17 Dec 2026.

## Needs Nathan
- Approve what-is-a-pneumatic-manipulator (set status: approved, approved_by) and its date.
- Issue 1: Red and Edie, then approval and date (proposed 31 Dec, fortnightly).
- Whether Insights articles show under the News tab.

## Not done (builder, not copy)
- Image: lines are dropped inside Insights articles. article_html() in scripts/build-pages.py calls blocks() but never outputs the `figures` it collects. Fix: after each blocks(chunk) call in article_html, append "".join(figures) and clear it. Tested on a throwaway copy: all 4 figures render.
- Issue 1 hero graphic needs exporting to WebP and placing under site/assets.
