# Checkbox, radio and switch

Source: Platforms Code components file, pages "Checkbox", "Radio" and "Switch". Values come from the generated CSS of the same Figma file. **To confirm from Figma:** the radio dot size, the label gap, and the read-only checkbox. CSS: `assets/css/components/dga-choice.css`.

All three are native `<input>` elements restyled with `appearance: none`. There is no hidden input and no JS, so keyboard support (Space, arrow keys inside a radio group), form submission, `required`, and screen reader roles all come from the browser.

## Markup

```html
<fieldset class="dga-choice-group">
  <legend>طريقة الاستلام</legend>
  <label class="dga-choice">
    <input type="radio" class="dga-radio" name="delivery" value="branch" required>
    <span class="dga-choice__text">زيارة الفرع</span>
  </label>
  <label class="dga-choice">
    <input type="radio" class="dga-radio" name="delivery" value="home">
    <span class="dga-choice__text">توصيل للمنزل
      <span class="dga-helper-text">خلال 3 أيام عمل</span>
    </span>
  </label>
</fieldset>

<label class="dga-choice">
  <input type="checkbox" class="dga-checkbox" name="terms" required>
  <span class="dga-choice__text">أوافق على الشروط والأحكام</span>
</label>

<label class="dga-choice">
  <input type="checkbox" role="switch" class="dga-switch" name="notify" checked>
  <span class="dga-choice__text">الإشعارات</span>
</label>
```

- Group related options in `<fieldset>` + `<legend>`, never in a `<div>` with a heading.
- The whole label is the click target; keep the text inside `<label>`.
- Indeterminate ("some selected") is set from JS: `input.indeterminate = true`.
- Switch = immediate on/off setting. Checkbox = a choice submitted with a form. A switch is `type="checkbox" role="switch"`.
- Read-only checkbox: `aria-readonly="true"`, and block the change (`onclick="return false"` or server-side). Disabled: `disabled`.

## Anatomy

| Part | Value |
| --- | --- |
| Label row `.dga-choice` | gap `spacing-xl` 16, Text md / Regular, `text-display` |
| Checkbox | 24 × 24 (`--sm` 20, `--xs` 16), radius `radius-xs` 2, 1px `control-border`, background `background-card` |
| Checkbox mark | white check or dash, 16px (14, 12) |
| Radio | 24 × 24 circle, 1px `control-border`; checked: border and 13px dot in the "on" color |
| Switch | 48 × 24 track, radius full, 1px `control-neutral-checked` outline, 16px knob 4px from the edge |
| Group `.dga-choice-group` | gap `spacing-lg` 12, legend `field-text-label` |
| Helper text | `.dga-helper-text` inside `.dga-choice__text`, gap `control-vertical-gap` 4 |

## Styles and states

| | Primary (default) | Neutral (`--neutral`) |
| --- | --- | --- |
| On color | `control-primary-checked` | `control-neutral-checked` (dark: `icon-default`*) |
| On, pressed | `control-primary-hovered` | `control-neutral-hovered` |
| Hover | 40px ripple circle `control-ripple-effect` behind the box; switch: 4px ripple ring, knob `control-neutral-hovered` | same |
| Pressed, off | background `control-pressed` | same |
| Focus | 2px `control-neutral-focused` outline, 2px offset | same |
| Disabled | checkbox: `border-disabled` + `background-disabled`; radio and switch: `global-control-disabled`; label and helper `text-default-disabled` | same |

Switch on: track in the "on" color, knob `icon-oncolor` (white) at the inline end. In RTL the knob starts on the right and moves left when on, following the reading direction.

\* Dark mode: Foundations `control-neutral-checked` is Neutral/600, which is 2.55:1 against the switch track and 1.97:1 against a card. The off switch uses `control-border` (7.46:1). The Neutral style "on" color uses `icon-default` (white, 14.54:1), with the checkbox mark and the switch knob drawn in the card color. See `references/accessibility-rtl.md#contrast`.
