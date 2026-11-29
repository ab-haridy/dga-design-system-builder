# Audit checklist (existing project, read-only)

Collect these before writing the report. Do not change any file while auditing. Record the evidence (file and line) for each finding.

`scripts/scan_project.py PROJECT` collects most of it in one JSON report, with file and line for each finding:
colors and their closest token (section 2), fonts and sizes (3), `lang`/`dir`, physical properties and breakpoints (4),
component-like classes (5), global selectors, `!important` and existing dark mode (6), removed outlines and `<img>`
without `alt` (7). Check by hand what it cannot see: the build (1), whether a component needs markup changes (5),
specific selectors (6), labels and link names (7). Approximate color matches are suggestions; confirm the role
token by where the color is used (a text color maps to a `--dga-text-*` role, not a background one).

## 1. Stack and build

- [ ] `detect_stack.py` output: stack, version, variant, Tailwind version, CSS frameworks.
- [ ] How the project builds and runs (`package.json` scripts, `composer`, theme activation). Run the build once if it is safe and quick, and note whether it passes **before** any change.
- [ ] Where global CSS is loaded (entry stylesheet, `styles.scss`, `globals.css`, `wp_enqueue_style`, `*.libraries.yml`).

## 2. Colors

- [ ] Every hard-coded color in CSS, SCSS, Tailwind config, `theme.json` and inline styles (hex, `rgb()`, `hsl()`, named colors). Count uses per value.
- [ ] Existing CSS variables or design tokens and what they map to.
- [ ] For each color: the closest Foundations token and whether the match is exact (same hex) or approximate.

## 3. Typography

- [ ] Font families and how they load (Google Fonts link, `@font-face`, `next/font`, theme fonts).
- [ ] Font sizes and line heights in use, mapped to the Platforms Code text styles (`Text xs`…`Display 2xl`).

## 4. Layout and direction

- [ ] `lang` and `dir` on `<html>`, and whether Arabic and English versions exist.
- [ ] Physical properties that break RTL: `margin-left/right`, `padding-left/right`, `left/right`, `text-align: left/right`, `float`.
- [ ] Container widths and breakpoints compared with Platforms Code (1280 container, 600 / 960 breakpoints).

## 5. Components

- [ ] Buttons, links, cards, form fields, alerts, tags, navigation, header and footer: where they are defined and how many variants exist.
- [ ] For each: the matching component in `references/components/` and whether it can be restyled with classes or needs markup changes.

## 6. Conflicts

- [ ] CSS frameworks (Bootstrap, Tailwind preflight, Material, PrimeNG…) and global element selectors (`button {}`, `a {}`, `h1 {}`) that will fight the `dga-` classes.
- [ ] Specific selectors (`#content h3`, `.page .btn`) that beat a single class.
- [ ] Dark mode that already exists (class names, `prefers-color-scheme` rules).

## 7. Accessibility baseline

- [ ] Focus styles removed (`outline: none` without a replacement).
- [ ] Inputs without labels, links without names, images without `alt`.
- [ ] Contrast problems in the current colors (run them through the same thresholds as `check_contrast.py`).

## 8. Attribution

- [ ] `attribution.py PROJECT --stack STACK` dry run: which file, `insert` or `update`, any `manual` items.
