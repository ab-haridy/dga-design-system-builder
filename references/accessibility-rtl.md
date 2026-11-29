# Accessibility and RTL

Target: WCAG 2.1 AA, which the DGA requires for government platforms.

## Contrast

`python3 scripts/check_contrast.py` resolves every text/background pair the components use, in light and dark mode, and fails below 4.5:1 for text and 3:1 for control boundaries and icons. Run it after any token change.

Result on 2026-10-27 (Foundations as published): 40 pairs, 3 failing cells, all in the Figma values themselves.

| Pair | Mode | Ratio | Cause in Foundations |
| --- | --- | --- | --- |
| `link-primary` on `background-white` | dark | 3.95 | `link-primary` stays Primary/600 in dark while the page turns Neutral/950 |
| `text-oncolor-secondary` on `background-nav-header` | dark | 1.90 | `text-oncolor-secondary` points to `Alpha/alpha-white-80`, which flips to black 80% in dark, while the nav header stays dark green |
| `field-border-default` on `field-background-default` | light | 2.51 | Neutral/400 input border on white is below the 3:1 needed for a control boundary (WCAG 1.4.11) |

Handling (approved 2026-10-27): keep the tokens verbatim, and have the component CSS use another Foundations token that passes. No new colors.

| Component use | Instead of | Use | Ratio |
| --- | --- | --- | --- |
| Links in dark mode | `link-primary` | `text-primary` (Primary/400 in dark) | 8.29 |
| Secondary text on the nav header | `text-oncolor-secondary` | `colors-alpha-white-80` | 6.13 in both modes |
| Input border, default state | `field-border-default` | `control-border` (Neutral/500) | 4.78 |

Added with the button (2026-10-27), same rule, dark mode only. Foundations keeps these button text colors unchanged in dark mode:

| Component use | Foundations token | Ratio on dark card | Use instead | Ratio |
| --- | --- | --- | --- | --- |
| Transparent button, hovered text | `button-background-primary-hovered` | 2.20 | `text-primary` | 6.43 |
| Transparent button, pressed text | `button-background-primary-pressed` | 1.34 | `link-primary-pressed` | 8.63 |
| Transparent button, selected text | `button-background-primary-selected` | 1.70 | `icon-primary-400` | 10.85 |
| Transparent destructive button, text | `button-background-danger-primary-*` | 3.01 | `text-error` | 5.22 |
| Secondary/outline/subtle destructive text | `text-error` on `danger-secondary-*` | 2.56 | `tag-text-error` | 7.97 |
| Read-only input border (light) | `border-neutral-primary` | 1.46 (on white) | `control-border` | 4.78 |
| Switch track outline and knob, off (dark) | `control-neutral-checked` | 2.55 (on switch track) | `control-border` | 7.46 |
| Neutral checkbox/radio/switch "on" color (dark) | `control-neutral-checked` | 1.97 (on card) | `icon-default` (mark and knob in the card color) | 14.54 |
| Outlined tag text and border (dark), per color | `tag-text-*`, `tag-border-*` | 1.68–1.93 text, 2.21–2.55 border (on card) | `text-success` / `text-info` / `text-warning` / `text-error` | 5.22–7.90 |
| Breadcrumb current page (light) | `text-default-disabled` | 2.51 (on white) | `text-secondary-paragraph` | 4.78 |
| Primary link (dark) | `link-primary` | 3.06 (on dark card) | `text-primary` | 6.43 |
| Primary link hover / pressed (light) | `link-primary-hovered` / `-pressed` | 2.26 / 1.68 | `button-background-primary-hovered` / `-pressed` | 6.60 / 10.81 |
| Primary link visited (dark) | `link-primary-visited` | 1.70 | `text-primary-sa-flag` | 12.79 |
| Neutral link pressed | `link-neutral-pressed` | 2.51 / 3.04 | `link-neutral-hovered` | 4.78 / 5.78 |
| On-color link pressed | `link-oncolor-pressed` | 4.21 (on nav header) | `link-oncolor-hovered` | 6.13 |
| Footer link hover (light) | `link-neutral-hovered` | 4.34 (on `background-neutral-100`) | `link-neutral` + underline | 9.25 |
| Brand footer link hover (dark) | `link-oncolor-hovered` | 3.64 (on `background-sa-flag`) | `link-oncolor` + underline | 4.75 |
| Input border in error state, required `*` on labels | `field-border-error` | 2.21 (on dark field/card) | `text-error` | 5.22 |

`SUBSTITUTED` in `scripts/check_contrast.py` lists every substitution, and the script fails if a substitute itself drops below the threshold.

`border-neutral-primary` (card border, 1.46:1 on white) is reported as decorative: the card is identified by its content and background, so 1.4.11 does not apply.

## RTL

- `dir="rtl"` and `lang="ar"` on `<html>`; `dir="ltr" lang="en"` for the English version. Every Figma component ships RTL and LTR variants.
- Logical properties only: `margin-inline-start`, `padding-inline`, `inset-inline-end`, `border-start-start-radius`. No `left`/`right` in component CSS.
- Directional icons (arrows, chevrons, "next") flip with `:dir(rtl)` / `[dir="rtl"]`; non-directional icons (search, close, check) do not.
- Numbers, dates and phone numbers inside Arabic text are wrapped in `<bdi>` or `dir="ltr"` spans when they mix with Latin text.

## Focus, motion, semantics

- Every interactive element shows a visible focus ring on `:focus-visible`; never remove the outline without a replacement.
- Carousels and other motion stop under `prefers-reduced-motion: reduce` and never auto-advance without a pause control.
- Native elements first: `<button>`, `<a>`, `<dialog>`, `<details>`, `<input>`, `<select>`. Custom JS only adds behavior; ARIA only where the native element cannot express the role.
