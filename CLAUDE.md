# Local business websites (LT/EN)

We build and renew websites for small local businesses in Lithuania. Sites are bilingual: Lithuanian is the default at `/`, English at `/en/`.

## Working style
- Read files before editing. Don't re-read unless changed.
- Thorough in reasoning, concise in output. No filler, emojis or em-dashes in chat.
- Don't guess APIs, versions, flags or package names. Check docs or code first.
- Simplest working solution. No frameworks, build tools or npm packages unless a client need requires it.
- After changes: commit and push to `main`. Never commit secrets (.env, API keys, client logins).

## How sites are built
- One shared template (`template/`), one content file per client (`clients/<slug>/site.json`).
- Client content goes in `site.json`, never hardcoded in `build.py` or the template.
- Generic UI labels live in `template/ui.json`. Every new label needs both `lt` and `en`.
- Build: `python3 build.py clients/<slug>`. Preview: `./preview.sh <slug>` then http://localhost:8000.
- Only Python stdlib in `build.py`.

## Quality bar (every client site)
- Mobile first. Check layout at 375px width. Sticky call/booking bar on mobile.
- Phone number is a `tel:` link and visible above the fold.
- One `<h1>` per page. Unique `<title>` and meta description per language.
- canonical + hreflang (lt, en, x-default), Open Graph, schema.org LocalBusiness JSON-LD with real address and hours.
- All images: descriptive `alt`, compressed (WebP, under 200 KB), `loading="lazy"` below the fold.
- Accessible: semantic HTML, keyboard usable, visible focus, colour contrast WCAG AA.
- No external scripts except the map embed and the form backend. Target Lighthouse 90+ on all four scores.

## Lithuanian copy
- Natural, correct Lithuanian with proper diacritics (ą č ę ė į š ų ū ž). No word-for-word translation from English.
- Prices as `25 €`, decimal comma (`3,5 t`), phone as `+370 6xx xxxxx`.

## Client data and honesty
- Never invent reviews, ratings, certifications or prices for a real client. Use only what the client gives us; leave a clear TODO otherwise.
- Demo/portfolio sites keep `"demo": true` so the fictional-business banner shows.
- Real client sites: GDPR note on the contact form; no tracking cookies without consent.
