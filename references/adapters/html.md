# Adapter: plain HTML

For static sites and server-rendered pages that link CSS files directly (no bundler, or a bundler that only copies files).

## Files

| What | Where |
| --- | --- |
| CSS layer, fonts, header JS, demo page | `assets/dga/` (or the project's static folder), via `scripts/copy_assets.py PROJECT --dest assets/dga --demo --apply` |
| Starter page (new project) | `index.html` from `assets/templates/html/index.html` |
| `DESIGN_SYSTEM.md`, `dga.config.json` | project root, via `scripts/write_docs.py` |
| Attribution | every page's `<head>`: `scripts/attribution.py PROJECT --stack html --apply` |

Keep `assets/dga/css` and `assets/dga/fonts` side by side: `dga.css` loads the fonts from `../fonts/`.

## Wiring

Every page:

```html
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="/assets/dga/css/dga.css">
</head>
…
<script src="/assets/dga/js/dga-header.js" defer></script>  <!-- only on pages with .dga-header -->
```

- Link `dga.css` **before** the project's own stylesheet, so project rules can extend it.
- Use root-relative or page-relative paths consistently; nested pages (`/services/x.html`) need `../assets/…` with relative paths.
- Components are plain markup from `references/components/*.md`. There is nothing to compile.

## New project

1. `copy_assets.py PROJECT --dest assets/dga --demo --apply`
2. Write `index.html` from the template, replacing `{{site_name}}`, `{{year}}` and `{{dga_path}}` (= `assets/dga`).
3. `write_docs.py PROJECT --stack html --mode new --dga-path assets/dga --demo-path assets/dga/dga-demo.html --file index.html --apply`
4. `attribution.py PROJECT --stack html --apply`
5. Verify: open `index.html` and `assets/dga/dga-demo.html` through a local server (`python3 -m http.server`), not `file://`. Check 1280 and 390 px, light and dark (`data-theme="dark"` on `<html>`), no horizontal scroll, fonts loaded (no 404 for `.woff2`).

## Existing project

- Find every page template or include that holds `<head>` (often a shared `header.html` or a server-side include) and link `dga.css` there once.
- Restyle existing markup by adding `dga-` classes; replace markup only where the component needs native elements (for example a `<div onclick>` that should be a `<button>`).
- Static site generators (Eleventy, Hugo, Jekyll): put the files in the passthrough or static folder and link from the base layout. The attribution goes into the base layout file: pass it to `attribution.py` with `--files`.
