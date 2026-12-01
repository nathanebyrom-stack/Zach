# Build-night report: contact form honeypot
Date: 2026-11-30
Branch: copy/contact-honeypot
Status: READY FOR REVIEW (draft PR, Nathan's merge click)
By: Vic (build night, Zach's AOE queue)

## Question (Zach, 30 Nov)
The live sweep saw a visible "Leave this empty" label on /contact/. Is the honeypot field (company-website) hidden from sighted users and from screen readers?

## Finding (verified this run: headless Chromium render of site/contact/index.html at main 8d3f4b2)
- Sighted users: hidden. The wrapper `<p class="visually-hidden">` computes to 1x1 px, position absolute, clip-path inset(50%). The rule is inlined on the page.
- Screen readers: NOT hidden. The accessibility tree read "Leave this empty" and a textbox, before Name. A screen-reader user could fill it and have their enquiry dropped as spam.
- Probable reason the sweep "saw" it: a text fetch reads the HTML without applying CSS.

## Fix
`aria-hidden="true"` on the wrapper `<p>` (scripts/build-pages.py line 220), then `python3 scripts/build-pages.py`. The diff is that one attribute in the generator and in site/contact/index.html; no other page changed.

Re-checked after the fix: the field is gone from the accessibility tree; it stays in the DOM (still submitted, so the spam trap still works); `netlify-honeypot="company-website"` and `data-netlify="true"` unchanged, so Netlify form detection is unaffected. No copy change, so no humanize or slop-gate pass needed.

## Not done
- Live form not submitted (send-test only on Nathan's word).
- www vs apex: response headers for aoeengineering.com and www.aoeengineering.com couldn't be read from the cloud shell (agent proxy 403 for both hosts). Not probed again, as the queue item asks.
