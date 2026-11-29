# Compliance record

Which reference every value in this skill comes from, and every correction made on the way in.

## Governing reference

Platforms Code (كود المنصات), the unified design system of the Digital Government Authority (DGA), as published by the DGA on Figma Community:

| File | Read on | Use |
| --- | --- | --- |
| Foundations - Platforms Code | 2026-10-27 | All tokens: 668 variables, 69 text styles, 11 effects, 8 grids |
| Components Library - Platforms Code | 2026-10-27 | Component anatomy, variants and states |

The site named in the files is design.dga.gov.sa.

Rule: when any other source disagrees with these files, the Figma value wins and the difference is listed below.

## How the tokens are produced

1. `source/foundations/*.txt` is a verbatim, read-only export of the Foundations variables and styles. Variable counts: Primitives 177, Themes 364, Spacing 104, Radius 8, Widths 12, Containers 3.
2. `scripts/build_tokens.py` turns that export into `references/tokens.json` and `assets/css/dga-tokens.css`. `--check` fails when the generated files are stale.
3. Names keep the Figma names, slugged, with the `--dga-` prefix. `Global/border-disabled` and `Global/control-disabled` clash with `Border/border-disabled` and `Controls/control-disabled`. They become `--dga-global-border-disabled` and `--dga-global-control-disabled`.

## Values not taken directly from Figma

| Item | Value used | Why |
| --- | --- | --- |
| Tablet and mobile breakpoints | tablet ≤ 959px, mobile ≤ 599px | The Foundations file has Desktop/Tablet/Mobile modes but no widths. The Nav Header variants use `<600`, `600>960` and `>960`. |
| Italic text styles | omitted | IBM Plex Sans Arabic has no italic. The single italic face in the file is Latin IBM Plex Sans. |
| Font family | `"IBM Plex Sans Arabic", "IBM Plex Sans", sans-serif` | Most text styles bind the family through a variable that resolves to IBM Plex Sans Arabic in the components file. IBM Plex Sans is added for Latin text. |
| `Text xs/Regular` line height | 18px | Set to `AUTO` in Figma. The other `Text xs` weights use 18px. |

## Corrections to the starter theme

Checked on 2026-10-27 against the theme file of the MIT-licensed starter project listed in `THIRD_PARTY_NOTICES.md`. The starter matches Foundations except for the items below.

| Starter variable | Starter value | Foundations | Action |
| --- | --- | --- | --- |
| `--color-link-oncolor-hovered` | `#ffffff` | `link-oncolor-hovered` = alpha-white-80 `#ffffffcc` | Use Foundations |
| `--color-neutral-primary-hover` | Neutral/300 at 80% | no such token | Dropped. Hover states use the component tokens, e.g. `button-background-neutral-hovered` |
| `--color-body-hover` | Neutral/50 at 80% | no such token | Dropped, same reason |
| `--color-oncolor-transparent-30` | `#ffffff4c` | alpha-white-30 `#ffffff4d` | Use Foundations (rounding difference) |
| `--color-brand-light`, `--spacing-md` | declared twice | — | One definition each |
| Spacing scale | no `xxs`, `2xl`, `7xl`, `9xl`–`11xl` | `Global/spacing-xxs` … `spacing-11xl` | Full scale from Foundations |
| Dark mode, responsive spacing, Secondary-Gold, Tertiary-Lavendar, shadows, grids | missing | defined in Foundations | Added from Foundations |

## Contrast substitutions

Three Foundations pairs fail WCAG 2.1 AA. The tokens stay as published, and components use another Foundations token in those places. The table and ratios are in `references/accessibility-rtl.md#contrast`.

## Rules that apply to every component

- Corner radius comes from the component's own token: buttons `radius-sm` (4px), cards `card-radius` (16px). No other radius values.
- Colors come from semantic tokens (Themes collection), never from primitives directly, so dark mode works.
- Component APIs do not accept free color overrides. Variants come from the Figma component properties.
- No third-party runtime libraries. Every component is native HTML plus the `dga-` CSS layer, with small first-party JS only where HTML alone cannot provide the behavior, and it still works without that JS.
