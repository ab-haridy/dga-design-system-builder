# Attribution in the generated project

Every project the skill builds or updates carries a short attribution in `<head>`: an HTML comment between start/end markers, plus `<meta name="generator">`. `scripts/attribution.py` writes it; never type it by hand.

```html
<!-- dga-design-system-builder:start
  نظام التصميم: مبني وفق معايير هيئة الحكومة الرقمية (DGA)
  Built with: dga-design-system-builder v1.0.0
  Source: https://github.com/ab-haridy/dga-design-system-builder
  Stack: nextjs | Tokens: v1.0.0 | Installed: 2026-10-27
  Docs: DESIGN_SYSTEM.md
dga-design-system-builder:end -->
<meta name="generator" content="dga-design-system-builder 1.0.0">
```

- The markers let a later run replace the block instead of adding a second one.
- The meta tag survives HTML minifiers and caching plugins that strip comments.
- It names the skill and the DGA standard only.

## Running it

```bash
python3 scripts/attribution.py PROJECT --stack STACK            # dry run: prints what would change, writes nothing
python3 scripts/attribution.py PROJECT --stack STACK --apply    # writes
```

- In an existing project, run the dry run while preparing the change report, and `--apply` only after the user approves.
- Exit code 1 means at least one item needs a person (`"action": "manual"`, with a `snippet` to paste).

## Where it goes

| Stack | File | What is written |
| --- | --- | --- |
| HTML | every `.html` page (or `--files`) | comment + meta right after `<meta charset>` (or after `<head>` when there is no charset tag) |
| Angular | `src/index.html` | same |
| Vue (Vite) | `index.html` | same |
| Vue (Nuxt) | `nuxt.config` | manual: `app.head.meta` with the generator |
| Next.js, app router | `app/layout.(tsx|jsx)` | `generator: "dga-design-system-builder 1.0.0", // dga-design-system-builder` in `export const metadata`; adds the export when missing |
| Next.js, pages router | `pages/_document.(tsx|jsx)` | `<meta name="generator" …/>` inside `<Head>` |
| WordPress | theme `functions.php` | a `wp_head` action (priority 1) that prints the comment and the meta, between `// …:start` and `// …:end` |
| Drupal | theme `templates/html.html.twig` | comment + meta after `<head>`; if the theme has no copy of the template, copy it from core first (manual) |

Next.js renders `<head>` through React, which drops HTML comments, so Next.js gets the meta tag only; the full details are in `DESIGN_SYSTEM.md`.

Manual cases (the script will not guess):
- Next.js `generateMetadata` (computed metadata) or a `generator` already set by someone else.
- Nuxt, where `<head>` lives in config.
- A Drupal theme without `templates/html.html.twig`.
- Pages without a `<head>` tag.
