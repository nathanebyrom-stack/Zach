# Report: v2 staging, Phase 0 first fixes
Date: 2026-11-30
Branch: v2/staging (copy of main at 8d3f4b2; live site untouched)
Status: PARTLY DONE

Plan: project doc claude/aoe/2026-11-30-website-audit-and-plan.md (Leo orchestrates, Zach second in command).

## Done
- F-01 drums-tipper.webp: trapped white background removed (arm loop, lower frame, edge halos). Checked on dark and light backgrounds.
- F-19 site/_redirects: old Wix /blank-4 → /services/, /blank-1 → /about/ (301). More to add from Ruby's URL list.
- F-23 site/_headers: HSTS, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy, asset caching. CSP left out on purpose: inline scripts (pre-paint, JSON-LD) need hashes first, or it breaks the menu.
- F-18 /contact/thanks/ noindex via header.
- F-11 Industries title: "Glazing" → "Windows & Doors" (page + content/pages/industries.md).
- F-14 Footer: "© 2026 AOE Engineering Ltd" on every page and the partial.

## Not done / next
- Apex vs www: set the Netlify primary domain to www in the dashboard (T1.2). Not done in _redirects: it could loop while apex is primary.
- F-02 strips-arm.webp re-cut (Iris).
- F-06/F-07 model captions: waiting for Red's verified image registry.
- Correction to the audit: F-10 "Service and support: Service." is screen-reader-only text, not visible. Low priority.
