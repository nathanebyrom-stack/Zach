"""Build the inner pages from content/pages/<page>.md: python3 scripts/build-pages.py (no dependencies).

Home (site/index.html) is hand-built and is not touched. Only these sections are rendered:
`## Section: <name>` blocks and `## CTA`. `## Meta` feeds <title> and the meta description.
`## Alt text` and `## Claims` are for the record and never reach the page.
"""
from pathlib import Path
import sys
import html
import json
import re

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.aoeengineering.com"
PAGES = [
    ("", "Home"), ("manipulators", "Manipulators"), ("gripping", "Gripping"),
    ("solutions", "Solutions"), ("services", "Services"),
    ("industries", "Industries"), ("about", "About"), ("contact", "Contact"),
]
BUILD = ["manipulators", "gripping", "solutions", "services", "industries", "about", "contact"]
# Sections held back from the live page until checked (see report).
HOLD = {("manipulators", "Mounting")}
# Sections shown without a section number (F-12: "Not your industry?" is not one of the four industries).
UNNUMBERED = {("industries", "Not your industry?")}
figures = []
HAS_INSIGHTS = False  # set in __main__ once the approved articles are known (WS10a)


def load_captions():
    """T2.3b/WS11a: one alt and one visible caption per ATIS photo, from content/image-captions.md (Zach's words,
    model names per Red's image registry). Every page uses the same pair, so pages stop disagreeing."""
    out = {}
    for line in (ROOT / "content/image-captions.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 3 and cells[0] not in ("image", "") and not set(cells[0]) <= set("-: "):
            out[cells[0]] = (cells[1], cells[2])
    return out


CAPTIONS = load_captions()


def figcaption(name):
    return f'<figcaption class="img-caption">{html.escape(CAPTIONS[name][1])}</figcaption>' if name in CAPTIONS else ""
# Full-frame photographs (not cut-outs): framed rather than floated on a light pool.
PHOTOS = {"kegs-in-situ"}
# Hero light-stage image per page: real ATIS cut-outs already in site/assets/atis, with alt and caption from
# content/image-captions.md (WS11a: no longer decorative). Chosen so the hero doesn't repeat a figure on the same page.
HERO_IMAGE = {
    "manipulators": "sheets-mirus300", "gripping": "strips-wide", "solutions": "doors-vacuum",
    "services": "bushings-pneumatic", "industries": "drums-mirus300", "about": "boilers-forks",
}
# Each page's hero takes a different tint from the brand range.
HERO_TINT = {"manipulators": "cobalt", "gripping": "teal", "solutions": "steel", "services": "cobalt",
             "industries": "teal", "about": "steel", "contact": "cobalt"}
INDUSTRY_PANELS = [  # (section heading, anchor, sector placeholder image, panel class)
    # T3.1/T3.2 (Nathan, 30 Nov): Nathan's four "Sector Placeholder" illustrations, not ATIS photos or real installations.
    ("Automotive", "automotive", "automotive", "ind-automotive"),
    ("Windows & Doors", "windows-doors", "windows-doors", "ind-windows"),
    ("Food & Beverage", "food-beverage", "food-beverage", "ind-food"),
    ("Defence", "defence", "defence", "ind-defence"),
]
SECTOR_NOTE = "The four pictures above are illustrations, not real installations."
MAIL = '<a href="mailto:davidogden@aoeengineering.com" aria-label="davidogden@aoeengineering.com">davidogden@<wbr>aoeengineering.com</a>'
PHONE = "03330 540735"
TEL = f'<a href="tel:+443330540735" class="tel">{PHONE}</a>'


PREPAINT = """<script>/* Set the header's mobile/desktop state before first paint so the menu swap never shifts the layout. */
(function () {
  var d = window.matchMedia('(min-width: 75rem)').matches;
  var t = document.querySelector('.menu-toggle');
  var n = document.getElementById('primary-navigation');
  if (t && n) { t.hidden = d; n.hidden = !d; t.setAttribute('aria-expanded', String(d)); }
})();
</script>"""


# WS7a colour themes (Dark / Light). "preview": head script + header switch on every page; "off": no script,
# no switch, every visitor sees Dark (theme-light.css stays inlined but only applies under html[data-theme="light"]).
# Release is Nathan's call (WS12). WS7b Starlight (Nova's spec, Leo 2 Dec): a third, opt-in theme; the device
# setting only ever picks Dark or Light. theme-starlight.css applies only under html[data-theme="starlight"].
THEMES = "preview"
# WS7b release switch (Leo's finish push, 5 Dec): STARLIGHT = "preview" keeps the third, opt-in Starlight theme;
# "off" ships Dark/Light only: no star button, the phone cycling button goes Dark <> Light, and a stored
# "starlight" choice falls back to the device setting. Nathan decides at release (pack code T2; Leo recommends off).
STARLIGHT = "off"
THEME_KEY = "aoe-theme"
THEME_HEAD = ("<!-- theme:start (scripts/build-pages.py) --><script>(function () { var t = null; try { t = localStorage.getItem('"
              + THEME_KEY + "'); } catch (e) {} if (t !== 'light' && t !== 'dark'" + (" && t !== 'starlight'" if STARLIGHT == "preview" else "") + ") t = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'; "
              "document.documentElement.setAttribute('data-theme', t); })();</script>\n  <script src=\"/js/theme.js\" defer></script><!-- theme:end -->")
SUN = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="10" cy="10" r="3.6"/><path d="M10 1.5v2.2M10 16.3v2.2M1.5 10h2.2M16.3 10h2.2M4 4l1.6 1.6M14.4 14.4 16 16M4 16l1.6-1.6M14.4 5.6 16 4"/></svg>'
MOON = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true" focusable="false"><path d="M12.6 2.2a7.9 7.9 0 1 0 5.2 12.6A6.6 6.6 0 0 1 12.6 2.2z"/></svg>'
STAR = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true" focusable="false"><path d="M10 1.8 11.9 8.1 18.2 10 11.9 11.9 10 18.2 8.1 11.9 1.8 10 8.1 8.1z"/></svg>'
THEME_LABELS = {"group": "Colour theme", "dark": "Dark theme", "light": "Light theme",  # Zach's words (WS7a, 1 Dec)
                "starlight": "Starlight theme",  # provisional (Leo, 2 Dec); Zach finalises, Nathan decides at release
                # WS7b: the single cycling button on phones (below 30rem). {current}/{next} take the names below.
                "cycle": "Colour theme: {current}. Switch to {next}.",
                "name_dark": "Dark", "name_light": "Light", "name_starlight": "Starlight"}
THEME_SWITCH = ('<!-- theme-switch:start --><div class="theme-switch' + ('' if STARLIGHT == "preview" else ' theme-switch--two') + '" role="group" aria-label="' + THEME_LABELS["group"] + '" data-cycle-label="' + THEME_LABELS["cycle"] + '">'
                '<button type="button" data-theme-set="dark" data-name="' + THEME_LABELS["name_dark"] + '" aria-pressed="false" aria-label="' + THEME_LABELS["dark"] + '">' + MOON + '</button>'
                '<button type="button" data-theme-set="light" data-name="' + THEME_LABELS["name_light"] + '" aria-pressed="false" aria-label="' + THEME_LABELS["light"] + '">' + SUN + '</button>'
                + ('<button type="button" data-theme-set="starlight" data-name="' + THEME_LABELS["name_starlight"] + '" aria-pressed="false" aria-label="' + THEME_LABELS["starlight"] + '">' + STAR + '</button>' if STARLIGHT == "preview" else '')
                + '</div><!-- theme-switch:end -->')


def theme_head():
    return THEME_HEAD if THEMES == "preview" else ""


def theme_switch():
    return THEME_SWITCH if THEMES == "preview" else ""


def navigation(current):
    links = []
    # News tab (Nathan, 14 Dec 2026): always in the menu, before Contact. Articles publish under it (Nathan, 17 Dec 2026).
    pages = PAGES[:-1] + [("news", "News")] + [PAGES[-1]]
    if SELECTOR == "release":  # own menu tab once released (Nathan, 8 Dec 2026)
        i = [slug for slug, _ in pages].index("manipulators") + 1
        pages = pages[:i] + [("manipulators/selector", "Manipulator selector (beta)")] + pages[i:]
    for slug, label in pages:
        href = f"/{slug}/" if slug else "/"
        active = ' aria-current="page"' if current == slug else ""
        if slug == "news" and current.startswith("news/"):
            active = ' aria-current="true"'  # article pages sit under News
        style = ' class="contact-link"' if slug == "contact" else ""
        links.append(f'<li><a href="{href}"{style}{active}>{label}</a></li>')
    return '<ul class="nav-list">' + "".join(links) + '</ul>'


def inline(text):
    text = html.escape(text, quote=False)
    text = text.replace("davidogden@aoeengineering.com", MAIL)
    text = text.replace(PHONE, TEL)  # virtual landline, 8 Dec 2026 (Dave 30 Nov; Nathan 8 Dec)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    if LINKIFY:
        text = linkify(text)
    return text


LINKIFY = False  # switched on only while rendering article bodies (pages keep their own link markup)
MD_LINK = re.compile(r"\[([^\]]+)\]\((/[^)\s]*|https://[^)\s]+)\)")
BARE_URL = re.compile(r"(?<![\"=>])(https://[^\s<]+[^\s<.,;:)])")


def linkify(text):
    """Article bodies: [text](/path/ or https://...) and bare https:// URLs become links (text is already escaped)."""
    def md(m):
        return f'<a href="{m.group(2)}">{m.group(1)}</a>'
    text = MD_LINK.sub(md, text)
    return BARE_URL.sub(lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>', text)


def image_size(name):
    """Read width/height straight from the WebP header (no dependencies), so every figure reserves its space (CLS 0)."""
    b = (ROOT / "site/assets/atis" / f"{name}.webp").read_bytes()
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        v = int.from_bytes(b[21:25], "little")
        return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def blocks(lines):
    """Turn a section's markdown lines into HTML: paragraphs, lists, tables, buttons."""
    out, para, items, rows, olist = [], [], [], [], []
    global figures

    def flush():
        nonlocal para, items, rows, olist
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            out.append('<ul class="tick-list">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        if rows:
            head, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
            t = '<div class="table-wrap"><table><thead><tr>' + "".join(f'<th scope="col">{inline(c)}</th>' for c in head) + "</tr></thead><tbody>"
            for r in body:
                t += "<tr>" + f'<th scope="row">{inline(r[0])}</th>' + "".join(f"<td>{inline(c)}</td>" for c in r[1:]) + "</tr>"
            out.append(t + "</tbody></table></div>")
        if olist:
            out.append('<ol class="source-list">' + "".join(f"<li>{inline(i)}</li>" for i in olist) + "</ol>")
        para, items, rows, olist = [], [], [], []

    for line in lines:
        s = line.strip()
        if not s or s.startswith("<!--"):
            flush(); continue
        if LINKIFY and s == "---":
            flush(); continue  # markdown rule in article bodies: the next heading already separates
        if s.startswith("Image:"):
            flush()
            name, alt = [x.strip() for x in s[6:].split("|", 1)]
            alt = CAPTIONS.get(name, (alt, ""))[0]
            cap = figcaption(name)
            w, h = image_size(name)
            if name in PHOTOS:
                figures.append(f'<figure class="section-figure figure-photo"><img src="/assets/atis/{name}.webp" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">{cap}</figure>')
            else:
                figures.append(f'<figure class="section-figure machine-stage" data-tilt><img class="machine" src="/assets/atis/{name}.webp" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">{cap}</figure>')
            continue
        if s.startswith("Button:"):
            flush()
            label = s[7:].strip()
            # No phone buttons: Dave's mobile removed from the site (Nathan, 30 Nov).
            href = "/contact/#consultation" if "consultation" in label.lower() else "/contact/"
            out.append(f'<a class="home-button" href="{href}">{inline(label)}</a>')
        elif s.startswith("- "):
            if para or rows or olist: flush()
            items.append(s[2:])
        elif LINKIFY and re.match(r"\d+\. ", s):  # numbered lists (article sources); pages unchanged
            if para or rows or items: flush()
            olist.append(s.split(". ", 1)[1])
        elif s.startswith("|"):
            if para or items: flush()
            rows.append([c.strip() for c in s.strip("|").split("|")])
        else:
            if items or rows: flush()
            para.append(s)
    flush()
    return "\n".join(out)


def parse(slug):
    text = (ROOT / "content/pages" / f"{slug}.md").read_text()
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    title = text.splitlines()[0].lstrip("# ").strip()
    sections, current = [], None
    for line in text.splitlines()[1:]:
        if line.startswith("## "):
            current = [line[3:].strip(), []]
            sections.append(current)
        elif current:
            current[1].append(line)
    meta = dict(sections and [])
    for name, body in sections:
        if name == "Meta":
            for l in body:
                if l.startswith("- Title tag:"): meta["title"] = l.split(":", 1)[1].strip()
                if l.startswith("- Meta description:"): meta["description"] = l.split(":", 1)[1].strip()
    return title, sections, meta


CSS_FILES = ["tokens", "shell", "home", "pages", "theme-light", "theme-starlight"]


def css_block():
    """Inline site/css/*.css (the source of truth) into the head: four render-blocking requests become none.
    Comments and whitespace are stripped only; nothing else is rewritten."""
    css = "".join((ROOT / "site/css" / f"{n}.css").read_text() for n in CSS_FILES)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css).replace("; ", ";").replace(" { ", "{").replace(" } ", "}").replace("{ ", "{").replace(" }", "}")
    return f"<!-- css:start (inlined from site/css by scripts/build-pages.py) --><style>{css.strip()}</style><!-- css:end -->"


def refresh_home():
    """Home is hand-built; only its inlined CSS and meta blocks are refreshed here."""
    path = ROOT / "site/index.html"
    doc = path.read_text()
    doc = re.sub(r"<!-- css:start.*?<!-- css:end -->", lambda m: css_block(), doc, flags=re.S)
    # Social/icon meta, built from Home's own <title> and meta description.
    title = html.unescape(re.search(r"<title>(.*?)</title>", doc).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)">', doc).group(1))
    block = "<!-- meta:start (scripts/build-pages.py) -->\n  " + meta_block(title, desc, f"{SITE}/") + "\n  <!-- meta:end -->"
    doc = re.sub(r"<!-- meta:start.*?<!-- meta:end -->", lambda m: block, doc, flags=re.S)
    doc = re.sub(r'<ul class="nav-list">.*?</ul>', lambda m: navigation(""), doc)
    # WS7a: theme head script + header switch (hand-built Home, kept in step with head()/shell()).
    doc = re.sub(r"\n  <!-- theme:start.*?<!-- theme:end -->", "", doc, flags=re.S)
    doc = re.sub(r"<!-- theme-switch:start -->.*?<!-- theme-switch:end -->\n    ", "", doc, flags=re.S)
    if THEMES == "preview":
        motion = "document.documentElement.classList.add('motion');</script>"
        doc = doc.replace(motion, motion + "\n  " + THEME_HEAD, 1)
        doc = doc.replace('<button class="menu-toggle"', THEME_SWITCH + '\n    <button class="menu-toggle"', 1)
    path.write_text(doc)


def masked(text):
    """Wrap each word of a heading in a mask so it can rise line by line (CSS only; visible without JS)."""
    return " ".join(f'<span class="mask"><span>{html.escape(w)}</span></span>' for w in text.split())


def page_hero(slug, title, intro_html, tall=False):
    img = HERO_IMAGE.get(slug)
    tint = HERO_TINT.get(slug, "steel")
    art = ""
    if img:
        w, h = image_size(img)
        art = f'''
    <figure class="page-hero-art machine-stage" data-tilt><img class="machine" src="/assets/atis/{img}.webp" width="{w}" height="{h}" alt="{html.escape(CAPTIONS[img][0])}" fetchpriority="high" decoding="async">{figcaption(img)}</figure>'''
    cls = f"page-hero tint-{tint}" + (" has-art" if img else "") + (" page-hero-tall" if tall else "")
    intro = f'\n      <div class="page-intro">{intro_html}</div>' if intro_html else ""
    return f'''  <section class="{cls}" aria-labelledby="page-title">
    <div class="container page-hero-grid">
      <div class="page-hero-copy">
        <p class="label">AOE Engineering</p>
        <h1 id="page-title" class="page-title">{masked(title)}</h1>{intro}
      </div>{art}
    </div>
  </section>'''


def industry_panels():
    out = []
    for i, (name, anchor, img, cls) in enumerate(INDUSTRY_PANELS, 1):
        frame = f'<span class="ind-frame"><img src="/assets/sectors/{img}-720.webp" width="720" height="405" alt="" loading="lazy" decoding="async"></span>'
        out.append(f'<li class="ind-panel {cls} has-photo has-sector"><a href="#{anchor}"><span class="ind-num" aria-hidden="true">{i:02d}</span>{frame}<span class="ind-name">{html.escape(name)}</span></a></li>')
    return '''  <section class="ind-panels-band" aria-label="Industries">
    <div class="container"><ul class="ind-panels">''' + "".join(out) + f'''</ul>
    <p class="ind-note">{SECTOR_NOTE}</p></div>
  </section>'''


def prefill_note():
    """WS9c prefill: note shown above the enquiry form once selector answers are copied in (preview only)."""
    if SELECTOR not in ("preview", "release"):
        return ""
    note = md_table(ROOT / "content/selector/selector-page.md")["prefill_note"]
    return f'\n  <p class="form-note" id="f-prefill-note" role="status" hidden>{html.escape(note)}</p>'


# T5.1 (WS5): upload fields are built but held until Legal's warning line (T5.2, Remmi) is in content/contact-form.md
# and Nathan releases them. "off" = no upload fields; "preview" = upload fields on (refuses to build without the warning).
UPLOADS = "preview"
UPLOAD_MAX_BYTES = 7 * 1024 * 1024  # Netlify Forms: 8 MB per request (docs.netlify.com/manage/forms/setup/); 1 MB left for the text


def form_words():
    """T5.1: the form's extra labels and messages (Zach's words) from content/contact-form.md."""
    return md_table(ROOT / "content/contact-form.md")


def upload_fields(w):
    if UPLOADS != "preview":
        return ""
    warning = w.get("upload_warning", "").strip()
    if not warning or warning == "PENDING-REMMI":
        sys.exit("build-pages: UPLOADS is on but content/contact-form.md has no upload_warning from Legal (T5.2). Not building.")
    # Remmi (Legal, 4 Dec): the privacy page update lands before uploads go on.
    if "attach files" not in privacy_text().lower():  # the rendered page must carry the UPLOADS block
        sys.exit("build-pages: UPLOADS is on but content/pages/privacy.md doesn't cover uploads yet (T5.2). Not building.")
    e = html.escape
    files = "".join(
        f'<div class="field"><label for="f-file-{i}">{e(w[f"upload_label_{i}"])}</label>'
        f'<input id="f-file-{i}" name="attachment-{i}" type="file" accept=".jpg,.jpeg,.png,.pdf,image/jpeg,image/png,application/pdf" aria-describedby="f-upload-warning f-upload-hint f-upload-error"></div>'
        for i in (1, 2, 3))
    return (f'\n  <fieldset class="field-wide upload-group" id="f-uploads" data-max-bytes="{UPLOAD_MAX_BYTES}" '
            f'data-error-type="{e(w["upload_error_type"])}" data-error-size="{e(w["upload_error_size"])}">'
            f'<legend>{e(w["upload_legend"])}</legend>'
            f'<p class="upload-warning" id="f-upload-warning">{e(warning)}</p>'
            f'<p class="form-note" id="f-upload-hint">{e(w["upload_hint"])}</p>'
            f'<div class="upload-files">{files}</div>'
            f'<p class="upload-error" id="f-upload-error" role="alert" hidden></p></fieldset>')


def contact_form():
    w = form_words()
    e = html.escape
    enctype = ' enctype="multipart/form-data"' if UPLOADS == "preview" else ""
    return f'''<form class="enquiry-form" name="enquiry" method="POST" action="/contact/thanks/"{enctype} data-netlify="true" netlify-honeypot="company-website">
  <input type="hidden" name="form-name" value="enquiry">
  <p class="visually-hidden" aria-hidden="true"><label>Leave this empty <input name="company-website" tabindex="-1" autocomplete="off"></label></p>''' + prefill_note() + f'''
  <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
  <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" autocomplete="organization"></div>
  <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
  <div class="field"><label for="f-phone">Phone <span>(optional)</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
  <div class="field field-wide"><label for="f-load">What do you need to lift or move?</label><textarea id="f-load" name="message" rows="5" required></textarea></div>
  <div class="field field-wide"><label for="f-weight">{e(w["weight_label"])} <span>(optional)</span></label><input id="f-weight" name="weight-kg" inputmode="decimal" autocomplete="off" aria-describedby="f-weight-hint"><p class="form-note" id="f-weight-hint">{e(w["weight_hint"])}</p></div>''' + upload_fields(w) + f'''
  <div class="field-wide field-check"><input id="f-consult" name="consultation" type="checkbox" value="Yes"><label for="f-consult">{e(w["consult_label"])}</label></div>
  <div class="field-wide field-check"><input id="f-workshop" name="workshop-adaptations" type="checkbox" value="Yes"><label for="f-workshop">{e(w["workshop_label"])}</label></div>
  <button class="home-button" type="submit">Send</button>
  <p class="form-note">We'll only use your details to reply to your enquiry. See our <a href="/privacy/">privacy policy</a>.</p>
</form>'''


# Share card and icons (launch polish, 25 Oct). Alt text reuses existing site words only.
OG_IMAGE = f"{SITE}/assets/brand/og-aoe.jpg"
OG_ALT = "AOE Engineering: Design. Supply. Fit. Service."
THEME = "#05080D"  # --color-bg in site/css/tokens.css


def meta_block(title, description, url):
    """Canonical, Open Graph, Twitter card, icons and theme colour. url=None (404) omits canonical and og:url."""
    t, d = html.escape(title), html.escape(description)
    lines = []
    if url:
        lines.append(f'<link rel="canonical" href="{url}">')
    lines += [
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="AOE Engineering">',
        '<meta property="og:locale" content="en_GB">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
    ]
    if url:
        lines.append(f'<meta property="og:url" content="{url}">')
    lines += [
        f'<meta property="og:image" content="{OG_IMAGE}">',
        '<meta property="og:image:type" content="image/jpeg">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{html.escape(OG_ALT)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{OG_IMAGE}">',
        f'<meta name="twitter:image:alt" content="{html.escape(OG_ALT)}">',
        '<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">',
        '<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        f'<meta name="theme-color" content="{THEME}">',
    ]
    return "\n  ".join(lines)


def head(title, description, slug, extra=""):
    canonical = f"{SITE}/{slug}/" if slug else f"{SITE}/"
    return f'''<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  {meta_block(title, description, None if slug == "404" else canonical)}
  <script>if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) document.documentElement.classList.add('motion');</script>{(chr(10) + '  ' + theme_head()) if theme_head() else ''}
  <link rel="preload" href="/assets/fonts/archivo-aoe.woff2" as="font" type="font/woff2" crossorigin>
  {css_block()}
  <script src="/js/menu.js" defer></script>
  <script src="/js/motion.js" defer></script>{extra}
</head>
<body>
'''


LABELS = {"manipulators": "Manipulators", "gripping": "Gripping", "solutions": "Solutions", "services": "Services",
          "industries": "Industries", "about": "About", "contact": "Contact"}
PAGE_TYPE = {"about": "AboutPage", "contact": "ContactPage", "manipulators": "CollectionPage"}


def json_ld(slug, title, description, section_names):
    """WS11c (F-21): Organization + WebPage + BreadcrumbList on every inner page; services and ATIS ranges listed
    from the page's own section headings only (no new claims). Home carries the full Organization (hand-built)."""
    url = f"{SITE}/{slug}/"
    org = {"@id": f"{SITE}/#organization"}
    graph = [
        {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "AOE Engineering", "url": f"{SITE}/",
         "logo": f"{SITE}/assets/brand/aoe-logo.png"},
        {"@type": PAGE_TYPE.get(slug, "WebPage"), "@id": url + "#webpage", "url": url, "name": title,
         "description": description, "inLanguage": "en-GB", "isPartOf": {"@id": f"{SITE}/#website"},
         "publisher": org, "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": LABELS[slug], "item": url}]},
    ]
    if slug == "services":
        names = [n for n in section_names if n not in ("How to start",)]
        graph.append({"@type": "ItemList", "@id": url + "#services", "name": "AOE Engineering services",
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
                          "@type": "Service", "name": n, "provider": org}} for i, n in enumerate(names)]})
    if slug == "manipulators":
        ranges = [n.split(":", 1) for n in section_names if n.startswith("ATIS") and ":" in n]
        graph.append({"@type": "ItemList", "@id": url + "#ranges", "name": "ATIS manipulator ranges supplied by AOE Engineering",
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
                          "@type": "Product", "name": n.strip(), "category": f"Industrial manipulator ({k.strip()})",
                          "brand": {"@type": "Brand", "name": "ATIS"}}} for i, (n, k) in enumerate(ranges)]})
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return '\n  <script type="application/ld+json">\n' + body + "\n  </script>"


def shell(slug):
    header = (ROOT / "scripts/partials/header.html").read_text().replace("{{NAV}}", navigation(slug)).replace("{{THEME_SWITCH}}", theme_switch())
    footer = (ROOT / "scripts/partials/footer.html").read_text().replace("{{NAV}}", navigation(slug))
    footer = footer.replace("{{PRIVACY_CURRENT}}", ' aria-current="page"' if slug == "privacy" else "")
    return header.strip() + "\n" + PREPAINT, footer.strip()


def build(slug):
    title, sections, meta = parse(slug)
    header, footer = shell(slug)
    body = [s for s in sections if s[0].startswith("Section: ")]
    intro, rest = body[0], body[1:]
    cta = next((s for s in sections if s[0] == "CTA"), None)
    parts = ['<main class="page-main" id="main" tabindex="-1">', page_hero(slug, title, blocks(intro[1]))]
    if slug == "industries":
        parts.append(industry_panels())
    figures.clear()
    n = 0
    flip = False
    for name, lines in rest:
        name = name[len("Section: "):]
        if (slug, name) in HOLD:
            continue
        numbered = (slug, name) not in UNNUMBERED
        n += 1
        sid = slugify(name)
        if slug == "contact" and name == "Book a free consultation":
            sid = "consultation"  # site-wide CTA target: /contact/#consultation (T4.1)
            lines = [l for l in lines if not l.startswith(("Fields:", "Button:", "Note under form:"))]
            content = blocks(lines) + "\n" + contact_form()
        else:
            content = blocks(lines)
        fig = "".join(figures); figures.clear()
        kind = "has-figure" if fig else "no-figure"
        if fig:
            flip = not flip
            kind += " flip" if not flip else ""
        tint = ("tint-a", "tint-b", "tint-c")[(n - 1) % 3]
        parts.append(f'''  <section class="home-section inner-section {tint} {kind}" id="{sid}-section" aria-labelledby="{sid}">
    <div class="container inner-grid">
      <div class="section-head">{f'<p class="sec-num" aria-hidden="true">{n:02d}</p>' if numbered else ''}<h2 id="{sid}">{html.escape(name)}</h2></div>
      <div class="section-copy">{content}</div>{fig}
    </div>
  </section>''')
    if cta:
        lead = selector_link() if slug == "manipulators" else ""
        parts.append(f'  <section class="home-section home-cta" aria-label="Contact"><div class="container">{lead}{blocks(cta[1])}</div></section>')
    parts.append("</main>")
    names = [n[len("Section: "):] for n, _ in rest if (slug, n[len("Section: "):]) not in HOLD]
    page_title, page_desc = meta.get("title", f"{title} | AOE Engineering"), meta.get("description", "")
    extra = json_ld(slug, page_title, page_desc, names)
    if slug == "contact" and SELECTOR in ("preview", "release"):
        extra += '\n  <script src="/js/contact-prefill.js" defer></script>'  # WS9c prefill (consented copy only)
    if slug == "contact" and UPLOADS == "preview":
        extra += '\n  <script src="/js/contact-upload.js" defer></script>'  # T5.1 upload type/size check
    doc = head(page_title, page_desc, slug, extra) + header + "\n\n" + "\n".join(parts) + "\n" + footer + "\n\n</body>\n</html>\n"
    target = ROOT / "site" / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)


# T5.2 privacy page (Remmi, 5 Dec): content/pages/privacy.md carries <!-- IF X --> … <!-- END X --> blocks.
# A block is kept only if its feature ships. ANALYTICS stays "off" until Nathan picks a tool (Remmi's 8 conditions).
# TRANSFERS stays "off" until Dave confirms the Netlify transfer safeguard (Remmi [CONFIRM] 2).
ANALYTICS = "off"
TRANSFERS = "off"
# Set to the release date at release (WS12). Until then the preview says it's a draft.
PRIVACY_UPDATED = "8 December 2026"


def privacy_text():
    """privacy.md with the IF blocks resolved for the current flags. Refuses visible [placeholders]."""
    text = (ROOT / "content/pages/privacy.md").read_text(encoding="utf-8")
    on = {"UPLOADS": UPLOADS == "preview", "THEMES": THEMES == "preview", "SELECTOR": SELECTOR in ("preview", "release"),
          "ANALYTICS": ANALYTICS == "on", "TRANSFERS": TRANSFERS == "on"}
    if on["THEMES"] and globals().get("STARLIGHT", "preview") == "preview":  # Remmi: swap the theme line if Starlight ships
        text = text.replace("If you choose a light or dark theme,", "If you choose a dark, light or Starlight theme,")

    def keep(m):
        flag = m.group(1)
        if flag not in on:
            sys.exit(f"build-pages: privacy.md has an IF block for unknown feature {flag}. Not building.")
        return m.group(2) if on[flag] else ""
    text = re.sub(r"<!-- IF (\w+) -->(.*?)<!-- END \1 -->", keep, text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = text.replace("[DATE OF RELEASE]", PRIVACY_UPDATED)
    left = re.findall(r"\[[A-Z][A-Z ,:]*[A-Z]\]|\[CONFIRM[^\]]*\]|\[Turn off[^\]]*\]", text.split("\n## ", 1)[-1])
    if left:
        sys.exit(f"build-pages: privacy page would show placeholder text {left}. Not building.")
    return text


def build_privacy():
    text = privacy_text()
    header, footer = shell("privacy")
    out = []
    for chunk in text.split("\n## ")[1:]:
        name, *lines = chunk.splitlines()
        out.append(f"<h2>{html.escape(name)}</h2>\n{blocks(lines)}")
    body = f'''<main class="page-main" id="main" tabindex="-1">
{page_hero("privacy", "Privacy policy", "")}
  <section class="home-section prose-section"><div class="container prose">{"".join(out)}</div></section>
</main>'''
    doc = head("Privacy Policy | AOE Engineering", "How AOE Engineering Ltd handles the personal data you send us.", "privacy").replace('<meta property="og:type"', '<meta name="robots" content="noindex">\n  <meta property="og:type"') + header + "\n\n" + body + "\n" + footer + "\n\n</body>\n</html>\n"
    (ROOT / "site/privacy/index.html").write_text(doc)


def build_simple(slug, title, h1, copy, description, path, noindex=True):
    header, footer = shell(slug)
    body = f'''<main class="page-main" id="main" tabindex="-1">
{page_hero(slug, html.unescape(h1), copy, tall=True)}
</main>'''
    doc = head(title, description, slug.strip("/"))
    if noindex:
        doc = doc.replace('<meta property="og:type"', '<meta name="robots" content="noindex">\n  <meta property="og:type"')
    (ROOT / "site" / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "site" / path).write_text(doc + header + "\n\n" + body + "\n" + footer + "\n\n</body>\n</html>\n")


# ---------- WS10a: /insights/ engine ----------
# Articles live in content/insights/<slug>.md with a front-matter block (see content/insights/README.md).
# Only articles with `status: approved` AND an `approved_by:` line are built (Nathan approves each one; plan WS10b).
# With no approved article, nothing is emitted: no /insights/ page, no nav link, no feed, no sitemap entry
# (truth rule: no promise of content we don't hold). AOE_INSIGHTS_DIR overrides the folder (tests only).
import os
from datetime import date as _date
from email.utils import format_datetime
from datetime import datetime, timezone

INSIGHTS_DIR = Path(os.environ.get("AOE_INSIGHTS_DIR", ROOT / "content/insights"))
# Articles publish under /news/ (Nathan, 17 Dec 2026: "if it's a news piece, it needs to go into news").
# Old /insights/ URLs 301 to /news/ via site/_redirects.
NEWS_PATH = "news"
INSIGHTS_LABEL = "News"
INSIGHTS_TITLE = "News | AOE Engineering"
INSIGHTS_DESC = "News and articles from AOE Engineering on manipulators, lifting and handling."
INSIGHTS_INTRO = "<p>News and articles from AOE Engineering on manipulators, lifting and handling.</p>"
REQUIRED = ("title", "slug", "description", "date", "status")


def read_article(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit(f"insights: {path.name} has no front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        raise SystemExit(f"insights: {path.name} is missing {', '.join(missing)}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta["slug"]):
        raise SystemExit(f"insights: {path.name} slug must be lower-case words joined by hyphens")
    meta["date"] = _date.fromisoformat(meta["date"])
    if meta.get("updated"):
        meta["updated"] = _date.fromisoformat(meta["updated"])
    if len(meta["description"]) > 155:
        raise SystemExit(f"insights: {path.name} description is over 155 characters")
    meta["body"] = m.group(2)
    return meta


def approved_articles():
    if not INSIGHTS_DIR.is_dir():
        return []
    out = []
    for path in sorted(INSIGHTS_DIR.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        a = read_article(path)
        if a["date"] > _date.today():
            continue  # future-dated: held until a build on or after its date (Quinn Q-2)
        if a["status"].lower() == "approved" and a.get("approved_by"):
            out.append(a)
    slugs = [a["slug"] for a in out]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("insights: two approved articles share a slug")
    return sorted(out, key=lambda a: (a["date"], a["slug"]), reverse=True)


def nice_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def article_html(body):
    """Body markdown: `## ` headings, paragraphs, `- ` lists, tables (same renderer as the pages), plus links."""
    global LINKIFY
    LINKIFY = True
    try:
        return _article_html(body)
    finally:
        LINKIFY = False


def _article_html(body):
    out, chunk = [], []
    def section(lines):
        # blocks() collects `Image:` lines into the global `figures`; emit them after their section's text.
        html_ = blocks(lines) + "".join(figures)
        figures.clear()
        return html_
    for line in body.splitlines():
        if line.startswith("## "):
            out.append(section(chunk)); chunk = []
            out.append(f'<h2 id="{slugify(line[3:])}">{html.escape(line[3:].strip())}</h2>')
        elif line.startswith("# "):
            continue  # the title comes from front matter
        else:
            chunk.append(line)
    out.append(section(chunk))
    return "\n".join(x for x in out if x)


def insights_json_ld(url, name, description, crumbs, article=None):
    graph = [
        {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "AOE Engineering", "url": f"{SITE}/",
         "logo": f"{SITE}/assets/brand/aoe-logo.png"},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]},
    ]
    if article:
        a = article
        graph.append({"@type": "Article", "@id": url + "#article", "headline": a["title"], "description": a["description"],
                      "datePublished": a["date"].isoformat(), "dateModified": (a.get("updated") or a["date"]).isoformat(),
                      "inLanguage": "en-GB", "mainEntityOfPage": url, "image": OG_IMAGE,
                      "author": {"@id": f"{SITE}/#organization"} if not a.get("author") or a["author"] == "AOE Engineering"
                      else {"@type": "Person", "name": a["author"]},
                      "publisher": {"@id": f"{SITE}/#organization"}})
    else:
        graph.append({"@type": "CollectionPage", "@id": url + "#webpage", "url": url, "name": name,
                      "description": description, "inLanguage": "en-GB", "breadcrumb": {"@id": url + "#breadcrumb"}})
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return '\n  <script type="application/ld+json">\n' + body + "\n  </script>"


FEED_LINK = f'\n  <link rel="alternate" type="application/rss+xml" title="AOE Engineering News" href="{SITE}/{NEWS_PATH}/feed.xml">'


def build_insights(articles):
    import shutil
    old_dir = ROOT / "site/insights"
    if old_dir.exists():
        shutil.rmtree(old_dir)  # pre-17 Dec output location; /insights/* now 301s to /news/
    out_dir = ROOT / "site" / NEWS_PATH
    if out_dir.exists():
        shutil.rmtree(out_dir)  # generated output only; rebuilt from content/insights every time
    if not articles:
        # No posts yet: News says so and stays out of search and the sitemap (truth rule: no invented news).
        build_simple("news", "News | AOE Engineering", "News", "<p>No news posted yet.</p>",
                     "News from AOE Engineering.", "news/index.html")
        return []
    header, footer = shell(NEWS_PATH)
    index_url = f"{SITE}/{NEWS_PATH}/"
    # Article pages
    for a in articles:
        url = f"{index_url}{a['slug']}/"
        title = f"{a['title']} | AOE Engineering"
        crumbs = [("Home", f"{SITE}/"), (INSIGHTS_LABEL, index_url), (a["title"], url)]
        byline = f'<p class="article-meta"><time datetime="{a["date"].isoformat()}">{nice_date(a["date"])}</time>'
        if a.get("author"):
            byline += f" · {html.escape(a['author'])}"
        byline += "</p>"
        body = f'''<main class="page-main" id="main" tabindex="-1">
{page_hero(NEWS_PATH, a["title"], byline + f"<p>{html.escape(a['description'])}</p>")}
  <section class="home-section prose-section"><div class="container prose"><article>{article_html(a["body"])}</article>
  <p class="article-back"><a href="/{NEWS_PATH}/">Back to {INSIGHTS_LABEL}</a></p></div></section>
</main>'''
        doc = head(title, a["description"], f"{NEWS_PATH}/{a['slug']}", insights_json_ld(url, a["title"], a["description"], crumbs, a) + FEED_LINK)
        doc = doc.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
        target = out_dir / a["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        a_header, a_footer = shell(f"{NEWS_PATH}/{a['slug']}")
        target.write_text(doc + a_header + "\n\n" + body + "\n" + a_footer + "\n\n</body>\n</html>\n")
    # Index page
    items = "".join(
        f'<li class="insight-item"><h2><a href="/{NEWS_PATH}/{a["slug"]}/">{html.escape(a["title"])}</a></h2>'
        f'<p class="article-meta"><time datetime="{a["date"].isoformat()}">{nice_date(a["date"])}</time></p>'
        f'<p>{html.escape(a["description"])}</p></li>' for a in articles)
    body = f'''<main class="page-main" id="main" tabindex="-1">
{page_hero(NEWS_PATH, INSIGHTS_LABEL, INSIGHTS_INTRO)}
  <section class="home-section prose-section"><div class="container prose"><ul class="insight-list">{items}</ul></div></section>
</main>'''
    crumbs = [("Home", f"{SITE}/"), (INSIGHTS_LABEL, index_url)]
    doc = head(INSIGHTS_TITLE, INSIGHTS_DESC, NEWS_PATH, insights_json_ld(index_url, INSIGHTS_LABEL, INSIGHTS_DESC, crumbs) + FEED_LINK)
    (out_dir / "index.html").write_text(doc + header + "\n\n" + body + "\n" + footer + "\n\n</body>\n</html>\n")
    # RSS 2.0
    def rfc822(d):
        return format_datetime(datetime(d.year, d.month, d.day, 9, 0, tzinfo=timezone.utc))
    esc = lambda t: html.escape(t, quote=False)
    entries = "".join(
        f"    <item>\n      <title>{esc(a['title'])}</title>\n      <link>{index_url}{a['slug']}/</link>\n"
        f"      <guid isPermaLink=\"true\">{index_url}{a['slug']}/</guid>\n      <pubDate>{rfc822(a['date'])}</pubDate>\n"
        f"      <description>{esc(a['description'])}</description>\n    </item>\n" for a in articles)
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n  <channel>\n'
            f"    <title>AOE Engineering News</title>\n    <link>{index_url}</link>\n    <description>{esc(INSIGHTS_DESC)}</description>\n"
            f"    <language>en-gb</language>\n    <lastBuildDate>{rfc822(articles[0]['date'])}</lastBuildDate>\n"
            f'    <atom:link href="{index_url}feed.xml" rel="self" type="application/rss+xml"/>\n{entries}  </channel>\n</rss>\n')
    (out_dir / "feed.xml").write_text(feed)
    return [(NEWS_PATH, articles[0]["date"])] + [(f"{NEWS_PATH}/{a['slug']}", a.get("updated") or a["date"]) for a in articles]


# ---------- WS9c: manipulator selector (shell) ----------
# /manipulators/selector/ from content/selector/: data (selector-data.json, WS9a), rules wording (RULES-WS9b.md §7)
# and page words (selector-page.md). Engine: site/js/selector-engine.js (tests: scripts/tests/test-selector.mjs).
# SELECTOR = "preview": built, noindex, not in nav or sitemap, preview banner. "off": page removed.
# "release" (built in Leo's finish push, 5 Dec, for Nathan's pack code S1 = A): no banner, indexable, in the sitemap,
# linked once from the /manipulators/ CTA (Zach's words in selector-page.md). The build refuses "release" unless
# content/selector/SIGNOFF.md records Nathan's sign-off and the named engineer (pack codes S1, N8e, R5).
# Nothing else is allowed until Nathan signs off the rules, values and test results (Jenny, 30 Nov). Release
# (WS12) needs Nathan's sign-off or SELECTOR = "off".
SELECTOR = "release"
SEL_DIR = ROOT / "site/manipulators/selector"


def md_table(path, after=None):
    """Read a `| key | text |` table (optionally the first table after a heading line starting with `after`)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if after:
        lines = lines[next(i for i, l in enumerate(lines) if l.startswith(after)):]
    out, started = {}, False
    for line in lines:
        if not line.startswith("|"):
            if started:
                break
            continue
        started = True
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 2 or cells[0].lower() == "key" or set(cells[0]) <= set("-: "):
            continue
        out[cells[0]] = html.unescape(cells[1])
    return out


SEL_HEADERS = "/manipulators/selector/*\n  X-Robots-Tag: noindex, nofollow\n"


def selector_signed_off():
    """SELECTOR = "release" needs Nathan's sign-off on file (S1 = A, N8e signer, R5)."""
    f = ROOT / "content/selector/SIGNOFF.md"
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    need = {"approved_by": r"^approved_by:[ \t]*Nathan\b.*\S", "signer": r"^signer:[ \t]*\S+"}
    missing = [k for k, rx in need.items() if not re.search(rx, text, re.M)]
    if missing:
        sys.exit(f"build-pages: SELECTOR is 'release' but content/selector/SIGNOFF.md lacks {', '.join(missing)} (Nathan's S1/N8e/R5). Not building.")


def selector_link():
    """The one link to the selector from the /manipulators/ CTA, only once it's released."""
    if SELECTOR != "release":
        return ""
    t = md_table(ROOT / "content/selector/selector-page.md")
    return (f'<div class="cta-selector"><p>{html.escape(t["manipulators_link_lead"])}</p>'
            f'<p><a href="/manipulators/selector/">{html.escape(t["manipulators_link_text"])}</a></p></div>')


def selector_headers():
    """X-Robots-Tag noindex on the selector while it's a preview; removed on release."""
    h = ROOT / "site/_headers"
    text = h.read_text(encoding="utf-8")
    has = SEL_HEADERS in text
    if SELECTOR == "preview" and not has:
        h.write_text(text.rstrip("\n") + "\n\n" + SEL_HEADERS)
    elif SELECTOR != "preview" and has:
        h.write_text(text.replace("\n" + SEL_HEADERS, "").replace(SEL_HEADERS, ""))


def build_selector():
    import shutil
    if SELECTOR == "off":
        if SEL_DIR.exists():
            shutil.rmtree(SEL_DIR)
        return
    if SELECTOR not in ("preview", "release"):
        raise SystemExit("selector: SELECTOR must be 'off', 'preview' or 'release'")
    if SELECTOR == "release":
        selector_signed_off()
    t = md_table(ROOT / "content/selector/selector-page.md")
    rules = md_table(ROOT / "content/selector/RULES-WS9b.md", after="## 7.")
    data = json.loads((ROOT / "content/selector/selector-data.json").read_text(encoding="utf-8"))
    caveat = "This is a guide. Speak to a consultant to find out more."
    if caveat not in (ROOT / "content/selector/RULES-WS9b.md").read_text(encoding="utf-8"):
        raise SystemExit("selector: fixed caveat missing from RULES-WS9b.md")
    e = lambda k: html.escape(t[k])

    def number(key, unknown):
        hint, err = f"sel-{key}-hint", f"sel-{key}-error"
        unk = (f'<label class="sel-unknown"><input type="checkbox" name="{key}-unknown" data-unknown-for="sel-{key}"> '
               f'{e("unknown_label")}</label>') if unknown else ""
        return (f'<div class="field sel-field"><label for="sel-{key}">{e(key + "_label")}</label>'
                f'<p class="sel-hint" id="{hint}">{e(key + "_hint")}</p>'
                f'<input id="sel-{key}" name="{key}" type="text" inputmode="decimal" autocomplete="off" aria-describedby="{hint} {err}">'
                f'<p class="sel-error" id="{err}" hidden></p>{unk}</div>')  # Echo 3.4: error sits next to its input

    def choice(key, opts):
        err = f"sel-{key}-error"
        radios = "".join(f'<label class="sel-option"><input type="radio" name="{key}" value="{v}"> {e(key + "_" + k)}</label>'
                         for k, v in opts)
        return (f'<fieldset class="sel-choice" aria-describedby="{err}"><legend>{e(key + "_label")}</legend>'
                f'<div class="sel-options">{radios}</div><p class="sel-error" id="{err}" hidden></p></fieldset>')

    form = f'''<form class="sel-form" id="sel-form" novalidate hidden>
      <fieldset class="sel-group"><legend>{e("legend_job")}</legend>
        {number("load", False)}{number("tooling", True)}{number("radius", True)}{number("travel", True)}
      </fieldset>
      <fieldset class="sel-group"><legend>{e("legend_setup")}</legend>
        {choice("mounting", [("floor", "floor"), ("overhead", "overhead"), ("rail", "rail"), ("mobile", "mobile")])}
        {choice("movement", [("lift", "lift"), ("rotate", "rotate"), ("tilt", "tilt")])}
        {choice("environment", [("standard", "standard"), ("atex", "atex"), ("other", "other")])}
        {choice("headroom", [("yes", "yes"), ("no", "no")])}
        {choice("cog", [("centred", "centred"), ("off", "off"), ("unknown", "unknown")])}
      </fieldset>
      <p class="sel-actions"><button class="home-button" type="submit">{e("submit")}</button> <button class="sel-toggle" type="reset" id="sel-reset">{e("reset_button")}</button></p>
    </form>'''
    cta_book, cta_mail = [x.strip() for x in rules["CTA"].split("·")]
    payload = json.dumps({"data": data, "page": t, "rules": rules, "caveat": caveat}, ensure_ascii=False).replace("</", "<\\/")
    header, footer = shell("manipulators/selector")
    banner = f'\n  <p class="sel-banner" role="note"><span class="container">{e("preview_banner")}</span></p>' if SELECTOR == "preview" else ""
    body = f'''<main class="page-main" id="main" tabindex="-1">{banner}
{page_hero("manipulators/selector", t["h1"], f"<p>{e('intro')}</p>")}
  <section class="home-section sel-section" aria-labelledby="sel-results-heading">
    <div class="container sel-grid">
      <noscript><p class="sel-nojs">{e("nojs")}</p><p class="sel-caveat"><strong>{html.escape(caveat)}</strong></p><p class="sel-cta"><a class="home-button" href="/contact/#consultation">{html.escape(cta_book)}</a> <span>{inline(cta_mail)}</span></p></noscript>
      {form}
      <div class="sel-results" id="sel-results" hidden>
        <h2 id="sel-results-heading">{e("results_heading")}</h2>
        <p class="sel-caveat"><strong>{html.escape(caveat)}</strong></p>
        <div id="sel-output" class="sel-output" aria-live="polite" tabindex="-1"></div>
        <div class="sel-copy" id="sel-copy" hidden><p class="sel-copy-row"><button class="sel-toggle" type="button" id="sel-copy-button">{e("copy_button")}</button> <span class="sel-hint" id="sel-copy-status" role="status"></span></p><textarea id="sel-copy-text" class="sel-copy-text" rows="8" readonly aria-label="{e("copy_button")}" hidden></textarea></div>
        <p class="sel-prefill" id="sel-prefill" hidden><button class="sel-toggle" type="button" id="sel-prefill-button" aria-describedby="sel-prefill-hint">{e("prefill_button")}</button> <span class="sel-hint" id="sel-prefill-hint">{e("prefill_hint")}</span></p>
        <p class="sel-cta"><a class="home-button" href="/contact/#consultation">{html.escape(cta_book)}</a> <span>{inline(cta_mail)}</span></p>
      </div>
    </div>
  </section>
</main>'''
    extra = ('\n  <link rel="stylesheet" href="/css/selector.css">\n  <script src="/js/selector-engine.js" defer></script>\n  <script src="/js/selector.js" defer></script>'
             f'\n  <script type="application/json" id="sel-data">{payload}</script>')
    doc = head(t["meta_title_release"] if SELECTOR == "release" else t["meta_title"], t["meta_description"], "manipulators/selector", extra)
    if SELECTOR == "preview":
        doc = doc.replace('<meta property="og:type"', '<meta name="robots" content="noindex, nofollow">\n  <meta property="og:type"')
    SEL_DIR.mkdir(parents=True, exist_ok=True)
    (SEL_DIR / "index.html").write_text(doc + header + "\n\n" + body + "\n" + footer + "\n\n</body>\n</html>\n")


if __name__ == "__main__":
    if SELECTOR == "release":
        selector_signed_off()  # refuse before any page is written (Quinn, A5 b)
    ARTICLES = approved_articles()
    HAS_INSIGHTS = bool(ARTICLES)
    for slug in BUILD:
        build(slug)
    build_privacy()
    build_simple("404", "Page not found | AOE Engineering", "That page has moved, or it never existed.",
                 '<p>Try the menu above, or head back to the home page.</p><a class="home-button" href="/">Back to home</a>',
                 "Page not found.", "404.html")
    build_simple("contact/thanks", "Thanks | AOE Engineering", "Thanks. We've got your message.",
                 f'<p>We\'ll get back to you soon. If it\'s urgent, email {MAIL}.</p><a class="home-button" href="/">Back to home</a>',
                 "Enquiry sent.", "contact/thanks/index.html")
    # News page (Nathan, 14 Dec 2026): built by build_insights below, from the approved articles,
    # or as the "No news posted yet" noindex page while there are none.
    refresh_home()
    insight_urls = build_insights(ARTICLES)
    build_selector()  # preview: never in the sitemap or nav; release: sitemap + one link from /manipulators/
    selector_headers()
    pages = [""] + BUILD + (["manipulators/selector"] if SELECTOR == "release" else [])
    urls = "".join(f"  <url><loc>{SITE}/{p + '/' if p else ''}</loc></url>\n" for p in pages)
    urls += "".join(f"  <url><loc>{SITE}/{p}/</loc><lastmod>{d.isoformat()}</lastmod></url>\n" for p, d in insight_urls)
    (ROOT / "site/sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    (ROOT / "site/robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("built:", ", ".join(BUILD + ["privacy", "404", "contact/thanks", "news", "sitemap.xml", "robots.txt"]),
          f"· news: {len(ARTICLES)} approved article(s)")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts/csp.py")], check=True)
