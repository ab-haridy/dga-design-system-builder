# Card

Source: Platforms Code components file, page "Card", component set `Card` (variables of the default variant read from Figma on 2026-10-27). The remaining values come from the generated CSS of the same file. **To confirm from Figma:** the selected look, the disabled look, and image and icon sizes. CSS: `assets/css/components/dga-card.css`.

## Types

| Figma `Type` | Element | Notes |
| --- | --- | --- |
| Default | `<article class="dga-card">` | Make the whole card clickable by putting the link on the title; it stretches over the card. |
| Expandable | `<details class="dga-card dga-card--expandable">` with `<summary>` | Opens and closes without JS; the chevron rotates 180°. |
| Selectable | `<label class="dga-card dga-card--selectable">` wrapping `<input type="checkbox|radio" class="dga-card__control">` | Use radio for "pick one", checkbox for "pick many". Selected state comes from `:checked`. |

## Effects

| Figma `Effect` | Class | Value |
| --- | --- | --- |
| With Shadow | `--shadow` | `shadow-md` |
| Stroke | `--stroke` | 1px inside `border-neutral-primary` |
| No Shadow | none | — |

## Anatomy

| Part | Class | Value |
| --- | --- | --- |
| Container | `.dga-card` | padding `spacing-xl` 16, gap `card-lg-gap` (24 / 24 / 16), radius `card-radius` 16, background `background-card` |
| Image | `__image` | full width, 200px high, `object-fit: cover`, radius `radius-lg` |
| Featured icon | `__icon` | 48 × 48 circle, background `background-brand-light`, icon 24px `icon-success` |
| Title | `__title` | Text lg / Bold, `text-display` |
| Description | `__description` | Text md / Regular, `text-default` |
| Title + description | `__body` | gap `text-content-gap` |
| Tags | `__tags` | gap `spacing-md`. Uses the Tag component. |
| Actions | `__actions` | gap `spacing-lg` 12, pushed to the bottom. Uses Button components. |

## States

| State | Look |
| --- | --- |
| Hover (clickable, expandable, selectable) | background `background-neutral-50` |
| Focused | 2px border `border-black` (the card reserves a 2px border in its own color, so nothing shifts) |
| Selected | 2px border `border-primary`, background `background-primary-25`. *To confirm from Figma.* |
| Disabled | transparent background, 1px `border-disabled`, text `text-default-disabled`, `cursor: not-allowed` |

## Markup

```html
<article class="dga-card dga-card--shadow">
  <span class="dga-card__icon" aria-hidden="true"><svg>…</svg></span>
  <div class="dga-card__body">
    <h3 class="dga-card__title"><a href="/services/renew">تجديد الهوية الوطنية</a></h3>
    <p class="dga-card__description">جدّد هويتك إلكترونيًا خلال دقائق.</p>
  </div>
  <div class="dga-card__actions">
    <a class="dga-btn dga-btn--secondary-outline dga-btn--md" href="/services/renew/details">التفاصيل</a>
  </div>
</article>

<details class="dga-card dga-card--stroke dga-card--expandable">
  <summary><span class="dga-card__body"><span class="dga-card__title">الشروط</span></span></summary>
  <p class="dga-card__description">…</p>
</details>

<label class="dga-card dga-card--stroke dga-card--selectable">
  <input class="dga-card__control" type="radio" name="plan" value="basic">
  <span class="dga-card__body"><span class="dga-card__title">الباقة الأساسية</span></span>
</label>
```

- Heading level follows the page outline (`h2`/`h3`/`h4`); the class sets the look.
- Cards with one destination: link on the title, not a wrapping `<a>` around the whole card, so screen readers announce a short link name. Secondary actions stay separate buttons.
- RTL: all spacing uses logical properties; the selectable control sits at the inline end.
