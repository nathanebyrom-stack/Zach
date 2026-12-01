# Insights articles (WS10a engine)

One file per article: `content/insights/<slug>.md`. `python3 scripts/build-pages.py` builds them.

```
---
title: Article title (also the h1 and the Article headline)
slug: lower-case-words-with-hyphens
description: One or two sentences, up to 155 characters (meta description, list page, RSS)
date: 2026-12-16
updated: (optional) 2026-12-20
author: (optional) AOE Engineering
status: draft
approved_by: (leave empty until Nathan approves)
---

Body in the same markdown as the pages: paragraphs, `## ` subheadings, `- ` lists, tables.
```

Rules:
- Only `status: approved` **with** an `approved_by:` line is built. Anything else stays in the repo and never reaches the site.
- With no approved article the site has no /insights/ page, no nav link, no feed and no sitemap entry.
- Each article goes Scott → Red (facts) → humanize → slop-gate → Edie → Nathan approves (plan WS10b). LOLER/PUWER pieces are held for Nathan's sign-off.
- Output: `/insights/`, `/insights/<slug>/` (Article + BreadcrumbList JSON-LD), `/insights/feed.xml` (RSS 2.0), sitemap entries with lastmod. "Insights" joins the main nav (before Contact) on every page, Home included.
- Test: `python3 scripts/tests/test-insights.py` (builds a throwaway copy with fixtures; never touches `site/`).
