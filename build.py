#!/usr/bin/env python3
"""Build a bilingual (LT/EN) static site for one client.

Usage:   python3 build.py clients/<slug>
Output:  dist/<slug>/index.html (LT), dist/<slug>/en/index.html (EN)
Preview: python3 -m http.server -d dist/<slug> 8000
"""
import datetime
import html
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template"
LANGS = {"lt": "", "en": "en"}  # language -> output subfolder
DEFAULT_LANG = "lt"

ICONS = {
    "diagnostics": "<polyline points='3 12 7 12 10 4 14 20 17 12 21 12'/>",
    "oil": "<path d='M12 2.7s-6 6.6-6 11.3a6 6 0 0 0 12 0c0-4.7-6-11.3-6-11.3z'/>",
    "brakes": "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='3'/><path d='M12 3v3M12 18v3M3 12h3M18 12h3'/>",
    "tire": "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='4'/><path d='M12 8V3M15.5 14l4.3 2.5M8.5 14l-4.3 2.5'/>",
    "ac": "<path d='M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9 4.9 19.1'/>",
    "wrench": "<path d='M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z'/>",
    "tag": "<path d='M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z'/><circle cx='7.5' cy='7.5' r='1.5'/>",
    "shield": "<path d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/><path d='m9 12 2 2 4-4'/>",
    "clock": "<circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/>",
    "check": "<circle cx='12' cy='12' r='9'/><path d='m8 12 3 3 5-6'/>",
    "phone": "<path d='M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z'/>",
    "pin": "<path d='M12 22s7-6.3 7-12a7 7 0 0 0-14 0c0 5.7 7 12 7 12z'/><circle cx='12' cy='10' r='2.5'/>",
    "mail": "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='m3 7 9 6 9-6'/>",
    "menu": "<path d='M4 7h16M4 12h16M4 17h16'/>",
}


def icon(name, cls="icon"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true">{ICONS[name]}</svg>')


def esc(value):
    return html.escape(str(value), quote=True)


class Page:
    def __init__(self, data, ui, lang):
        self.d, self.lang, self.u = data, lang, ui[lang]
        self.b = data["business"]
        self.prefix = "../" if LANGS[lang] else ""  # path back to site root

    def t(self, value):
        """Pick the current language from {"lt": .., "en": ..}; pass plain values through."""
        if isinstance(value, dict) and self.lang in value:
            return value[self.lang]
        return value

    def url(self, lang):
        sub = LANGS[lang]
        return self.d["site_url"].rstrip("/") + "/" + (sub + "/" if sub else "")

    # ---------- sections ----------
    def head(self):
        d, b = self.d, self.b
        title, desc = self.t(d["meta"]["title"]), self.t(d["meta"]["description"])
        alternates = "".join(
            f'<link rel="alternate" hreflang="{l}" href="{self.url(l)}">' for l in LANGS)
        schema = {
            "@context": "https://schema.org",
            "@type": "AutoRepair",
            "name": b["name"],
            "url": self.url(self.lang),
            "telephone": b["phone"],
            "email": b["email"],
            "address": {"@type": "PostalAddress", "streetAddress": b["street"],
                        "addressLocality": b["city"], "postalCode": b["postal"],
                        "addressCountry": b["country"]},
            "openingHours": [h["schema"] for h in d["contact"]["hours"] if h.get("schema")],
            "aggregateRating": {"@type": "AggregateRating", "ratingValue": b["rating"],
                                "reviewCount": b["review_count"]},
        }
        favicon = ("data:image/svg+xml," + quote(
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='7' "
            f"fill='{d['theme']['accent']}'/><text x='16' y='23' font-family='Arial' font-weight='700' "
            f"font-size='19' text-anchor='middle' fill='#111'>{b['name'][0]}</text></svg>"))
        return f"""<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{self.url(self.lang)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{self.url(DEFAULT_LANG)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{self.url(self.lang)}">
<meta property="og:locale" content="{'lt_LT' if self.lang == 'lt' else 'en_GB'}">
<meta name="theme-color" content="#111317">
<link rel="icon" href="{favicon}">
<link rel="stylesheet" href="{self.prefix}style.css">
<style>:root{{--accent:{d['theme']['accent']}}}</style>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>"""

    def header(self):
        u, b = self.u, self.b
        other = "en" if self.lang == "lt" else "lt"
        switch_href = self.prefix + (LANGS[other] + "/" if LANGS[other] else "")
        nav = [("services", u["nav_services"]), ("why", u["nav_why"]), ("process", u["nav_process"]),
               ("reviews", u["nav_reviews"]), ("faq", u["nav_faq"]), ("contact", u["nav_contact"])]
        links = "".join(f'<li><a href="#{i}">{esc(label)}</a></li>' for i, label in nav)
        demo = (f'<div class="demo-banner">{esc(u["demo_banner"])}</div>' if self.d.get("demo") else "")
        return f"""{demo}<a class="skip" href="#main">{esc(u['skip'])}</a>
<header class="site-header">
  <div class="container header-row">
    <a class="logo" href="#top"><span class="logo-mark">{esc(b['name'][0])}</span><span>{esc(b['name'])}<small>{esc(self.t(b['tagline']))}</small></span></a>
    <nav class="nav" id="nav" aria-label="{esc(u['menu'])}"><ul>{links}</ul></nav>
    <div class="header-actions">
      <a class="lang" href="{switch_href}" hreflang="{other}" lang="{other}" title="{esc(u['switch_label'])}">{esc(u['switch_short'])}</a>
      <a class="btn btn-accent btn-sm hide-sm" href="tel:{b['phone']}">{icon('phone')}{esc(b['phone_display'])}</a>
      <button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="{esc(u['menu'])}">{icon('menu')}</button>
    </div>
  </div>
</header>"""

    def hero(self):
        h, u, b = self.d["hero"], self.u, self.b
        years = datetime.date.today().year - b["founded"]
        return f"""<section class="hero" id="top">
  <div class="container hero-inner">
    <p class="eyebrow">{esc(self.t(h['eyebrow']))}</p>
    <h1>{esc(self.t(h['title']))}</h1>
    <p class="lead">{esc(self.t(h['lead']))}</p>
    <div class="cta-row">
      <a class="btn btn-accent btn-lg" href="tel:{b['phone']}">{icon('phone')}{esc(u['call'])}</a>
      <a class="btn btn-ghost btn-lg" href="#contact">{esc(u['book'])}</a>
    </div>
    <ul class="trust">
      <li><strong>★ {b['rating']}</strong> {b['review_count']} {esc(u['reviews_suffix'])}</li>
      <li><strong>{years}</strong> {esc(u['years_suffix'])}</li>
      <li>{icon('shield')}{esc(self.t(h['badge']))}</li>
    </ul>
  </div>
</section>"""

    def services(self):
        s, u = self.d["services"], self.u
        cards = ""
        for it in s["items"]:
            price = (f'{esc(u["from"])} <strong>{it["price"]} €</strong>' if it.get("price") is not None
                     else esc(u["quote"]))
            cards += f"""<article class="card service">
  <div class="card-icon">{icon(it['icon'])}</div>
  <h3>{esc(self.t(it['title']))}</h3>
  <p>{esc(self.t(it['text']))}</p>
  <p class="price">{price}</p>
</article>"""
        return f"""<section class="section" id="services">
  <div class="container">
    <div class="section-head"><h2>{esc(self.t(s['title']))}</h2><p>{esc(self.t(s['lead']))}</p></div>
    <div class="grid grid-3">{cards}</div>
  </div>
</section>"""

    def why(self):
        w = self.d["why"]
        items = "".join(f"""<div class="why-item">{icon(it['icon'])}<div><h3>{esc(self.t(it['title']))}</h3><p>{esc(self.t(it['text']))}</p></div></div>"""
                        for it in w["items"])
        return f"""<section class="section section-dark" id="why">
  <div class="container">
    <div class="section-head"><h2>{esc(self.t(w['title']))}</h2></div>
    <div class="grid grid-4">{items}</div>
  </div>
</section>"""

    def process(self):
        p = self.d["process"]
        steps = "".join(f"""<li class="step"><span class="step-num">{n}</span><h3>{esc(self.t(it['title']))}</h3><p>{esc(self.t(it['text']))}</p></li>"""
                        for n, it in enumerate(p["items"], 1))
        return f"""<section class="section" id="process">
  <div class="container">
    <div class="section-head"><h2>{esc(self.t(p['title']))}</h2></div>
    <ol class="grid grid-4 steps">{steps}</ol>
  </div>
</section>"""

    def reviews(self):
        r, b, u = self.d["reviews"], self.b, self.u
        cards = "".join(f"""<figure class="card review"><div class="stars" aria-hidden="true">★★★★★</div><blockquote>{esc(self.t(it['text']))}</blockquote><figcaption>{esc(it['name'])}</figcaption></figure>"""
                        for it in r["items"])
        return f"""<section class="section section-muted" id="reviews">
  <div class="container">
    <div class="section-head"><h2>{esc(self.t(r['title']))}</h2><p><strong>★ {b['rating']}</strong> · {b['review_count']} {esc(u['reviews_suffix'])}</p></div>
    <div class="grid grid-3">{cards}</div>
  </div>
</section>"""

    def faq(self):
        f = self.d["faq"]
        items = "".join(f"""<details><summary>{esc(self.t(it['q']))}</summary><p>{esc(self.t(it['a']))}</p></details>"""
                        for it in f["items"])
        return f"""<section class="section" id="faq">
  <div class="container narrow">
    <div class="section-head"><h2>{esc(self.t(f['title']))}</h2></div>
    <div class="faq">{items}</div>
  </div>
</section>"""

    def contact(self):
        c, u, b, d = self.d["contact"], self.u, self.b, self.d
        rows = "".join(
            f"<tr><th scope='row'>{esc(self.t(h['days']))}</th><td>{esc(h['time']) if h.get('time') else esc(u['closed'])}</td></tr>"
            for h in c["hours"])
        options = "".join(f"<option>{esc(self.t(it['title']))}</option>" for it in d["services"]["items"])
        address = f"{b['street']}, {b['postal']} {b['city']}"
        map_src = "https://www.google.com/maps?q=" + quote(b.get("map_query") or address) + "&output=embed"
        action = d.get("form_action") or ""
        form_attrs = (f'action="{esc(action)}" method="post"' if action
                      else f'data-mailto="{esc(b["email"])}" data-subject="{esc(u["f_subject"])}" data-sent="{esc(u["f_sent"])}"')
        return f"""<section class="section section-muted" id="contact">
  <div class="container">
    <div class="section-head"><h2>{esc(self.t(c['title']))}</h2><p>{esc(self.t(c['lead']))}</p></div>
    <div class="contact-grid">
      <div class="contact-info card">
        <h3>{esc(u['hours'])}</h3>
        <table class="hours">{rows}</table>
        <ul class="contact-list">
          <li>{icon('pin')}<span><small>{esc(u['address'])}</small>{esc(address)}</span></li>
          <li>{icon('phone')}<span><small>{esc(u['phone'])}</small><a href="tel:{b['phone']}">{esc(b['phone_display'])}</a></span></li>
          <li>{icon('mail')}<span><small>{esc(u['email'])}</small><a href="mailto:{esc(b['email'])}">{esc(b['email'])}</a></span></li>
        </ul>
        <iframe class="map" title="{esc(u['map_title'])}" src="{map_src}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
      </div>
      <form class="card form" id="booking" {form_attrs}>
        <label>{esc(u['f_name'])}<input name="name" autocomplete="name" required></label>
        <label>{esc(u['f_phone'])}<input name="phone" type="tel" autocomplete="tel" required></label>
        <label>{esc(u['f_car'])}<input name="car"></label>
        <label>{esc(u['f_service'])}<select name="service">{options}<option>{esc(u['f_service_other'])}</option></select></label>
        <label>{esc(u['f_message'])}<textarea name="message" rows="4"></textarea></label>
        <button class="btn btn-accent btn-lg" type="submit">{esc(u['f_submit'])}</button>
        <p class="form-note">{esc(u['f_note'])}</p>
        <p class="form-status" role="status" hidden></p>
      </form>
    </div>
  </div>
</section>"""

    def footer(self):
        b, u = self.b, self.u
        year = datetime.date.today().year
        return f"""<footer class="site-footer">
  <div class="container footer-row">
    <p><strong>{esc(b['name'])}</strong> · {esc(self.t(b['tagline']))} · {esc(b['street'])}, {esc(b['city'])}</p>
    <p>© {year} {esc(b['name'])}. {esc(u['rights'])}</p>
  </div>
</footer>
<div class="mobile-cta">
  <a class="btn btn-accent" href="tel:{b['phone']}">{icon('phone')}{esc(u['call'])}</a>
  <a class="btn btn-ghost" href="#contact">{esc(u['book'])}</a>
</div>"""

    def render(self):
        body = "\n".join([self.hero(), self.services(), self.why(), self.process(),
                          self.reviews(), self.faq(), self.contact()])
        return f"""<!DOCTYPE html>
<html lang="{self.lang}">
{self.head()}
<body>
{self.header()}
<main id="main">
{body}
</main>
{self.footer()}
<script src="{self.prefix}main.js" defer></script>
</body>
</html>
"""


def build(client_dir):
    client_dir = Path(client_dir).resolve()
    data = json.loads((client_dir / "site.json").read_text(encoding="utf-8"))
    ui = json.loads((TEMPLATE / "ui.json").read_text(encoding="utf-8"))
    out = ROOT / "dist" / client_dir.name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for asset in ("style.css", "main.js"):
        shutil.copy(TEMPLATE / asset, out / asset)
    assets = client_dir / "assets"
    if assets.is_dir():
        shutil.copytree(assets, out / "assets")
    for lang, sub in LANGS.items():
        target = out / sub if sub else out
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(Page(data, ui, lang).render(), encoding="utf-8")
    print(f"Built {out}")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(sys.argv[1])
