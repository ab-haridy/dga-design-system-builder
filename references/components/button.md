# Button

Source: Platforms Code components file, page "Buttons", component set `Button` (read 2026-10-27). CSS: `assets/css/components/dga-button.css`.

## Markup

```html
<button type="button" class="dga-btn dga-btn--primary">حفظ</button>
<a class="dga-btn dga-btn--secondary-outline dga-btn--md" href="/apply">قدّم الآن</a>
<button type="button" class="dga-btn dga-btn--subtle dga-btn--icon" aria-label="إغلاق">
  <svg class="dga-btn__icon" aria-hidden="true">…</svg>
</button>
<button type="button" class="dga-btn dga-btn--secondary-solid dga-btn--destructive">حذف</button>
```

- Use `<button>` for actions and `<a>` for navigation; never a `<div>`.
- Icon-only buttons need `aria-label`. Icons inside buttons get `aria-hidden="true"`.
- Toggle buttons use `aria-pressed`; this also gives the Selected look.
- Prefer `disabled` on `<button>`; on `<a>` use `aria-disabled="true"` and remove `href`.

## Anatomy and sizes

| Size | Class | Height | Inline padding | Gap | Text style | Icon | Icon-only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Large | default / `--lg` | 40 | `buttons-lg-padding` 16 | `buttons-lg-gap` 4 | Text md / Medium | 24 | 40 × 40 |
| Medium | `--md` | 32 | `buttons-md-padding` 12 | `buttons-md-gap` 4 | Text sm / Medium | 20 | 32 × 32 |
| Small | `--sm` | 24 | `buttons-sm-padding` 8 | `buttons-sm-gap` 4 | Text xs / Medium | 16 | 24 × 24 |

Radius `radius-sm` (4). Icon sizes and icon-only dimensions come from the generated CSS of the same Figma file. The icons are not measured in Figma yet, so recheck against Figma when possible.

## Styles × states (background / text / border)

| Style | Default | Hovered | Pressed | Selected | Disabled |
| --- | --- | --- | --- | --- | --- |
| Primary | `button-background-primary-default` / `text-oncolor-primary` | `…-primary-hovered` | `…-primary-pressed` | `…-primary-selected` | `background-disabled` / `text-default-disabled` |
| Neutral (black) | `button-background-black-default` / `text-oncolor-primary` | `…-black-hovered` | `…-black-pressed` | `…-black-selected` | same as Primary |
| Secondary-Solid | `button-background-neutral-default` / `text-default` | `…-neutral-pressed` | `…-neutral-pressed` | `…-neutral-selected` | same as Primary |
| Secondary-Outline | none, border `border-neutral-primary` / `text-default` | bg `…-neutral-default`, border `border-neutral-secondary` | bg `…-neutral-pressed` | bg `…-neutral-selected` | border `border-neutral-secondary`, text disabled |
| Subtle | none / `text-default` | `…-neutral-default` | `…-neutral-pressed` | `…-neutral-selected` | text disabled |
| Transparent | none / `text-default` | text `button-background-primary-hovered` | text `…-primary-pressed` | text `…-primary-selected` | text disabled |

Focused (all styles): the default look plus a 2px inside stroke `border-black`, or `border-white` with `--on-color`. Implemented as `outline: 2px; outline-offset: -2px` on `:focus-visible`, so it shows in forced-colors mode too.

Borders are Figma "inside" strokes and are drawn with an inset `box-shadow`, so the button size never changes between states.

### Destructive

| Style | Background (default / hovered / pressed / selected) | Text | Border |
| --- | --- | --- | --- |
| Primary | `button-background-danger-primary-*` | `text-oncolor-primary` | — |
| Secondary-Solid | `button-background-danger-secondary-*` | `text-error` | — |
| Secondary-Outline | none, then `danger-secondary-*` | `text-error` | `border-error-light` |
| Subtle | none, then `danger-secondary-*` | `text-error` | — |
| Transparent | none | `button-background-danger-primary-*` | — |

### On color

For brand or dark surfaces (nav header, hero). Primary and Neutral share one look: background `button-background-oncolor-*`, text `text-default`, focus ring `border-white`. Disabled uses `button-background-disabled-on-color` / `text-default-oncolor-disabled`. A destructive Primary stays red on color, with a white focus ring.

Figma difference kept out: "Primary + On-color + Selected" uses `oncolor-pressed` where "Neutral + On-color + Selected" uses `oncolor-selected`. The CSS uses `oncolor-selected` for both.

## Behavior

- Keyboard: native `<button>`/`<a>` behavior, no extra JS.
- RTL: the order of icon and label follows the document direction automatically (flex + logical padding). Add `dga-btn__icon--directional` to arrows and chevrons so they mirror in RTL.
- Small (24px) meets the WCAG 2.2 minimum target size of 24 × 24; prefer Medium or Large for primary actions on touch screens.
- No free color overrides: there is no prop or class to set arbitrary colors.
