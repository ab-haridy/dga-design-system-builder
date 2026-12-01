# Changelog

## 1.1.1 — 2026-12-01

Fixes found by running the skill on a real Next.js 13 + Tailwind 3 + shadcn/ui project.

### Fixed
- `detect_stack.py`: a Next.js project is on the app router only when `app/layout.*` exists; an `app/` folder that holds only CSS is the pages router.
- `report.py`: Tailwind version printed as text, Tailwind 4 detection, and the pages-router wiring file (`pages/_app`).
- `scan_project.py`: JavaScript member names in JSX/TSX are no longer read as CSS classes, `className={variable}` is ignored, and a `lang`/`dir` set from code is reported as dynamic.

### Added
- Physical Tailwind utilities (`ml-`, `mr-`, `pl-`, `pr-`, `left-`, `right-`, `text-left` …) are counted, each with its logical replacement.
- shadcn/ui awareness: the report proposes mapping `tailwind.config` colors to `var(--dga-…)`, and `references/adapters/nextjs.md` has the full mapping.
- The report shows the 15 most used colors and puts the full color table in an appendix.

## 1.1.0 — 2026-12-01

### Added
- **WordPress adapter**: block theme starter (`theme.json` generated from the tokens, templates, header and footer parts, patterns, `dga-*` button styles) and a classic-theme path. Tested on WordPress 6.8.
- **Drupal adapter**: standalone theme with Single Directory Components (button, card, alert), dga templates for the page, menu, breadcrumb, pager, tabs and forms, and block placement on install. Requires Drupal 10.3+. Tested on Drupal 11.3.
- **Existing projects**: `scripts/report.py` drafts the change report (read-only), `scripts/upgrade_check.py` lists only what changed since a previous install.
- `scripts/write_docs.py` writes `DESIGN_SYSTEM.md` and `dga.config.json`; `scripts/write_template.py` copies a theme starter; `scripts/build_theme_json.py` builds the WordPress presets.
- Skip link (`dga-skip-link`) and `dga-visually-hidden` in the shell component, used by every starter template.
- Test scenarios in `evals/` (new project, existing project and upgrade for each stack) and fixtures in `tests/fixtures/`.

### Changed
- **Attribution is required** in every project: the repository URL is in the `<head>` comment and `<meta name="generator">` (Next.js: `generator` metadata), `DESIGN_SYSTEM.md`, `dga.config.json`, and a `/*! … */` notice at the top of `dga.css`.
- `scan_project.py` reads Angular inline templates and styles, and React style objects (`marginLeft`).

### Fixed
- `attribution.py` no longer matches `<head>` written inside comments, and no longer stamps the skill's own demo page.

## 1.0.0 — 2026-11-29

First public release: tokens, fonts, RTL, light and dark themes, CSS components, and adapters for HTML, Next.js, Angular and Vue.
