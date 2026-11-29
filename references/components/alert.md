# Inline Alert and Notification

Source: Platforms Code components file, pages "Inline Alert" and "Notification". Values come from the generated CSS of the same Figma file. **To confirm from Figma:** the icon set and sizes, and the notification backgrounds (the generated CSS uses `notification-background-*-light`, which Foundations does not define, so `background-*-50` is used). CSS: `assets/css/components/dga-alert.css`.

| Component | Use it for |
| --- | --- |
| Inline Alert | A message about part of the page, placed next to it: a form section, a step, a result. |
| Notification | A message about the whole page or service, as a full-width banner at the top. |
| Notification Toast | A short-lived message after an action. Separate component (needs JS). |

## Markup

```html
<div class="dga-alert dga-alert--success" role="status">
  <span class="dga-alert__icon" aria-hidden="true"><svg>…</svg></span>
  <div class="dga-alert__body">
    <p class="dga-alert__title">تم الإرسال</p>
    <p class="dga-alert__text">استلمنا طلبك برقم <bdi dir="ltr">REQ-2026-0042</bdi>.</p>
    <div class="dga-alert__actions">
      <a class="dga-btn dga-btn--secondary-outline dga-btn--md" href="/requests/42">متابعة الطلب</a>
    </div>
  </div>
  <button type="button" class="dga-btn dga-btn--subtle dga-btn--sm dga-btn--icon dga-alert__close" aria-label="إغلاق">…</button>
</div>

<div class="dga-notification dga-notification--warning" role="status">
  <span class="dga-notification__icon" aria-hidden="true"><svg>…</svg></span>
  <p class="dga-notification__text"><strong>تنبيه:</strong> تنتهي صلاحية هويتك خلال 30 يومًا. <a href="/renew">جدّدها الآن</a></p>
  <button type="button" class="dga-btn dga-btn--subtle dga-btn--sm dga-btn--icon dga-notification__close" aria-label="إغلاق">…</button>
</div>
```

- `role="status"` for information, success and warning; `role="alert"` only for errors that need attention now. A message inserted after page load is announced; one present at load is read in order.
- The icon is decorative (`aria-hidden`); the title or the bold lead word carries the type ("تنبيه:", "خطأ:"), so the meaning does not depend on color.
- Codes, reference numbers and Latin words inside Arabic text go in `<bdi dir="ltr">`, otherwise the punctuation jumps and the code splits across lines.
- The close button hides the message; in JS remove the element or set `hidden`. Move focus to a sensible place if the alert had focus.

## Inline Alert

| Part | Value |
| --- | --- |
| Container | padding `spacing-xl` 16 / `spacing-3xl` 24, radius `radius-md` 8, 1px border, gap `spacing-lg` 12 |
| Strip | 8px on the inline-start edge (right in RTL); on screens ≤ 599px it moves to the top and the content stacks |
| Icon | 24px, `icon-{type}` (neutral: `icon-neutral`) |
| Title | Text md / Semibold, `text-display` |
| Text | Text md / Regular, `text-primary-paragraph` |
| Actions | Button components, gap `spacing-md` 8; stacked full width on mobile |
| Close | Subtle small icon button at the inline end |

| Type | White background (default): strip | Filled (`--filled`): background / border / strip |
| --- | --- | --- |
| Neutral | `background-neutral-200` | — |
| Info | `background-info` | `background-info-25` / `border-info-light` / `colors-blue-400` |
| Success | `background-success` | `background-success-25` / `border-success-light` / `colors-green-400` |
| Warning | `background-warning` | `background-warning-25` / `border-warning-light` / `background-warning` |
| Error | `background-error` | `background-error-25` / `border-error-light` / `colors-red-400` |

White background: `background-notification-white` with a `border-neutral-primary` border.

## Notification

| Part | Value |
| --- | --- |
| Container | full width, padding `notification-alert-v-padding` 8 / `notification-alert-h-padding` 24 (16 on mobile), gap `notification-gap` 16 (8 on mobile), 2px bottom border |
| Content | centered on wide screens, start-aligned on mobile; Text md |
| Icon | 20px, the text color |
| Link | underlined, the text color |

| Type | Background | Text and icon | Bottom border |
| --- | --- | --- | --- |
| Neutral | `background-neutral-50` | `text-primary-paragraph` | `background-black` |
| Info | `background-info-50` | `text-info` | `background-info` |
| Success | `background-success-50` | `text-success` | `background-success` |
| Warning | `background-warning-50` | `text-warning` | `background-warning` |
| Critical | `background-error-50` | `text-error` | `background-error` |

All text and icon pairs pass AA in both themes (checked by `scripts/check_contrast.py`), so no substitutions are needed here.
