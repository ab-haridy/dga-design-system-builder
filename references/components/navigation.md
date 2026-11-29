# Breadcrumb, Pagination and Accordion

Source: Platforms Code components file, pages "Breadcrumb", "Pagination" and "Accordions". Values come from the generated CSS of the same Figma file. **To confirm from Figma:** breadcrumb text size, the collapsed breadcrumb (">5 levels" dropdown), and the pagination "more pages" dropdown. CSS: `assets/css/components/dga-nav.css`.

All three work without JS: links, a list, and `<details>`.

## Breadcrumb

```html
<nav class="dga-breadcrumb" aria-label="مسار التنقل">
  <ol>
    <li><a href="/">الرئيسية</a></li>
    <li><a href="/services">الخدمات</a></li>
    <li><span aria-current="page">تجديد الهوية الوطنية</span></li>
  </ol>
</nav>
```

| Part | Value |
| --- | --- |
| Items | Text md, `link-neutral`; hover `link-neutral-hovered` + underline; gap `spacing-xs` 4 |
| Separator | 16px chevron, `text-default-disabled`, pointing in the reading direction (mirrored in RTL), decorative (CSS only) |
| Current page | `aria-current="page"`, not a link, `text-secondary-paragraph`* |

\* Foundations uses `text-default-disabled` for the current page, 2.51:1 on white. The current page is not disabled, so it uses `text-secondary-paragraph` (4.78:1). See `references/accessibility-rtl.md#contrast`.

More than five levels: Figma collapses the middle levels into a "…" menu. That needs JS and is not part of this layer yet; on small screens let the list wrap.

## Pagination

```html
<nav class="dga-pagination" aria-label="الصفحات">
  <ul>
    <li><a class="dga-pagination__arrow" href="?page=1" aria-label="الصفحة السابقة"><svg aria-hidden="true">…</svg></a></li>
    <li><a href="?page=1">1</a></li>
    <li><a href="?page=2" aria-current="page">2</a></li>
    <li><a href="?page=3">3</a></li>
    <li><span class="dga-pagination__gap" aria-hidden="true">…</span></li>
    <li><a href="?page=12">12</a></li>
    <li><a class="dga-pagination__arrow" href="?page=3" aria-label="الصفحة التالية"><svg aria-hidden="true">…</svg></a></li>
  </ul>
</nav>
```

| Size | Class | Item | Padding |
| --- | --- | --- | --- |
| Medium | default | 32 × 32 | `pagination-item-md-padding` 6 |
| Small | `--sm` | 24 × 24, Text sm | `pagination-item-sm-padding` 4 |
| Large | `--lg` | 40 × 40 | `pagination-item-lg-padding` 8 |

- Gap `spacing-md` 8, radius `radius-sm` 4, Text md, tabular digits.
- Hover: `background-neutral-100`. Pressed: 2px inside `border-black`. Focus: 2px `border-black` outline.
- Current page: `aria-current="page"`, Semibold, 3px `background-primary` bar under the number (4px in from each side).
- Arrows point in the reading direction: in RTL "previous" points right. On the first or last page, drop the `href` and add `aria-disabled="true"`.
- Server-rendered links (`?page=n`) work in every stack. For JS-driven lists, use `<button>` instead of `<a>`; the styles are the same.

## Accordion

```html
<div class="dga-accordion-group">
  <details class="dga-accordion">
    <summary>ما المستندات المطلوبة؟</summary>
    <div class="dga-accordion__body"><p>صورة شخصية حديثة، والهوية الحالية.</p></div>
  </details>
  <details class="dga-accordion">
    <summary>كم تستغرق الخدمة؟</summary>
    <div class="dga-accordion__body"><p>تصدر الهوية الجديدة خلال 3 أيام عمل.</p></div>
  </details>
</div>
```

| Size | Class | Header padding |
| --- | --- | --- |
| Large | default | `spacing-xl` 16 |
| Medium | `--md` | `spacing-lg` 12 / `spacing-xl` 16 |
| Small | `--sm` | `spacing-md` 8 / `spacing-xl` 16 |

| Part | Value |
| --- | --- |
| Item | 1px top border `border-neutral-primary`; the group adds the bottom border to the last item |
| Header (`<summary>`) | Text md / Semibold, `text-default`; hover `button-background-neutral-hovered`; pressed `button-background-neutral-pressed`; focus 2px inside `border-black` |
| Chevron | 16px, `icon-default`, at the inline end (`--leading`: before the title), turns 180° when open |
| Body | Text md / Regular, `text-primary-paragraph`; padding 8 top, 24 bottom, 16 start, 48 end (`--leading`: 48 start, 0 end) |
| Flush (`--flush`) | the top rule stops 16px short of each side |

- `<details>`/`<summary>` give keyboard support (Enter/Space) and the expanded state to screen readers with no JS.
- Only one open at a time: give every `<details>` in the group the same `name` attribute (supported in current browsers; older ones simply allow several open).
- To link to an answer, give the `<details>` an `id` and render it with `open` when the page is requested for that answer, or add one line of JS that sets `open` on `location.hash` match.
