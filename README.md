# Local business websites

Bilingual (LT/EN) static websites for small local businesses, built from one template.

## Layout
- `template/` – shared design: `style.css`, `main.js`, `ui.json` (generic LT/EN labels)
- `clients/<slug>/site.json` – one client's content (business info, services, hours, reviews...)
- `clients/<slug>/assets/` – optional images, copied as-is
- `build.py` – generates `dist/<slug>/` (LT at `/`, EN at `/en/`)

## Use
```bash
./preview.sh                       # build + serve the demo at http://localhost:8000
./preview.sh <slug> 8001           # another client / port
python3 build.py clients/<slug>    # build only
```

## New client
Copy `clients/demo-autoservisas` to `clients/<new-slug>`, edit `site.json`
(set `"demo": false`, real contacts, `site_url`, accent colour), then build.

The booking form opens the visitor's email app unless `form_action` is set to a form
backend URL (e.g. Formspree, Web3Forms).

Each site includes SEO basics: meta description, canonical + hreflang, Open Graph,
schema.org `AutoRepair` JSON-LD, mobile sticky call bar.
