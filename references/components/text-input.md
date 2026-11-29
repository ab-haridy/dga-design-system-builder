# Text input, textarea, select, label and helper text

Source: Platforms Code components file, pages "Text input" (`Text Input`, `Label`) and the helper text used inside them. Values come from the generated CSS of the same Figma file. **To confirm from Figma:** paddings, the focus bar, and the prefix/suffix look. CSS: `assets/css/components/dga-field.css`.

## Markup

```html
<div class="dga-field">
  <label class="dga-label" for="mobile">رقم الجوال <span class="dga-label__required" aria-hidden="true">*</span></label>
  <div class="dga-input" dir="ltr">
    <span class="dga-input__affix">+966</span>
    <input class="dga-input__field" id="mobile" type="tel" inputmode="tel"
           required autocomplete="tel-national" aria-describedby="mobile-help">
  </div>
  <p class="dga-helper-text" id="mobile-help">سيصلك رمز التحقق على هذا الرقم</p>
</div>
```

Error:

```html
<div class="dga-input">
  <input class="dga-input__field" id="email" type="email" aria-invalid="true" aria-describedby="email-error">
</div>
<p class="dga-helper-text dga-helper-text--error" id="email-error">
  <span class="dga-helper-text__icon" aria-hidden="true"><svg>…</svg></span>
  أدخل بريدًا إلكترونيًا صحيحًا
</p>
```

- The `<label for>` must match the input `id`. Never use the placeholder as the label.
- Required fields: `required` on the input plus a visual `*` with `aria-hidden="true"`. The browser and screen readers announce "required" from the attribute.
- Helper and error text are linked with `aria-describedby`. Error state is driven by `aria-invalid="true"`, so the look and the announced state never disagree.
- Phone numbers, emails, URLs and codes: set `dir="ltr"` on the `.dga-input` container (not only the input), so the digits and the affix read left to right inside an RTL page. Keep the label and helper text in the page direction.

## Anatomy

| Part | Class | Value |
| --- | --- | --- |
| Field stack | `.dga-field` | gap `field-label-gap` 8 |
| Label | `.dga-label` | Text md / Regular (`--md`: Text sm), `field-text-label`; `--semibold` for weight 600; gap `label-gap` 4 |
| Required mark | `.dga-label__required` | `field-border-error` |
| Container | `.dga-input` | height 40 (`--md`: 32), inline padding `spacing-md` 8, gap `spacing-xs` 4, radius `radius-sm` 4, 1px border, background `field-background-default` |
| Text | `.dga-input__field` | Text md / Regular in both sizes, `text-default`; placeholder `field-text-placeholder` |
| Icon | `.dga-input__icon` | 20px (`--md`: 16px), `field-border-hovered` |
| Affix | `.dga-input__affix` | Text md, `text-secondary-paragraph` |
| Helper | `.dga-helper-text` | Text sm / Regular (`--sm`: Text xs), `text-primary-paragraph`, gap 8, block padding 4 |

## Styles and states

| | Default | Lighter (`--lighter`) | Darker (`--darker`) |
| --- | --- | --- | --- |
| Rest | border `control-border`* | no border, bg `field-background-lighter` | no border, bg `field-background-darker` |
| Hover | border `field-border-hovered` | border `field-border-default` | border `field-border-default` |
| Focus | 2px bottom bar `field-border-pressed`, grows from the center | same + border `field-border-default` | same, bg switches to `field-background-default` |
| Error | border and bar `field-border-error` (dark: `text-error`*) | same | same |
| Read-only | rest border (see *), no hover change, text `field-text-readonly` | same | same |
| Disabled | border `border-disabled`, all text `text-default-disabled`, no focus bar | same | same |

\* Foundations uses `field-border-default` (Neutral/400), which is 2.51:1 on white, below the 3:1 a control boundary needs. Light mode uses `control-border` (Neutral/500, 4.78:1) instead. Dark mode keeps `field-border-default` (3.04:1). The error border `field-border-error` is 2.21:1 on the dark field, so dark mode uses `text-error` (5.22:1). See `references/accessibility-rtl.md#contrast`.

In dark mode the Darker style keeps a `field-border-default` border: `field-background-darker` equals `background-card` there (Neutral/800), so without it the field disappears on a card.

Read-only: Foundations uses `border-neutral-primary`, 1.46:1 on white. Read-only fields stay focusable, so WCAG 1.4.11 applies, and they use the rest border instead (approved 2026-10-27). They differ from editable fields by having no hover change and by `field-text-readonly`.

## Textarea

Same container and states as the text input, with the textarea paddings from Foundations. Pages "Textarea" in the components file. **To confirm from Figma:** the default height and the custom scrollbar.

```html
<div class="dga-field">
  <label class="dga-label" for="note">ملاحظات</label>
  <div class="dga-input dga-input--textarea">
    <textarea class="dga-input__field" id="note" rows="4" maxlength="500" aria-describedby="note-count"></textarea>
  </div>
  <p class="dga-helper-text dga-helper-text--counter" aria-live="polite"><span dir="ltr" id="note-count">0 / 500</span></p>
</div>
```

| Part | Value |
| --- | --- |
| Container `--textarea` | block padding `textarea-container-padding-top-and-bottom` 12, inline padding `textarea-container-padding-left-and-right` 16, height grows with the content |
| Field | at least 3 lines (72px), `resize: vertical` (Figma `Resize` property) |
| Counter `--counter` | aligned to the inline end, tabular digits. Keep the numbers in a `dir="ltr"` span: in an RTL paragraph "9 / 500" would show as "500 / 9". Updating it needs one line of JS on `input`. |

## Select (native)

Single choice from a list. Uses the browser's `<select>`, so the option list, type-ahead, keyboard and the mobile picker come for free. Page "Dropdown Input" in the components file. The custom menu with multi-select, search and groups is a separate, JS-based component.

```html
<div class="dga-field">
  <label class="dga-label" for="city">المدينة <span class="dga-label__required" aria-hidden="true">*</span></label>
  <div class="dga-input dga-input--select">
    <select class="dga-input__field" id="city" required>
      <option value="" disabled selected hidden>اختر المدينة</option>
      <option>الرياض</option>
      <option>جدة</option>
    </select>
  </div>
</div>
```

| Part | Value |
| --- | --- |
| Container `--select` | inline padding `dropdown-container-padding-left-and-right` 16; sizes as the text input (40, `--md` 32) |
| Chevron | 20px (`--md` 16), `icon-default`, at the inline end (left in RTL); drawn on the container so it follows the theme; `text-default-disabled` when disabled |
| Gap before the chevron | `dropdown-icon-content` 4 |
| Placeholder | a hidden, disabled first option with `required` on the select; shown in `field-text-placeholder` until a value is chosen |
| Options | the browser's own list; colors `text-default` on `background-menu` where the browser allows styling |
