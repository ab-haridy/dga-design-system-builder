# Tag and Status Tag

Source: Platforms Code components file, page "Tags" (`Tag`, `Status Tag`). Values come from the generated CSS of the same Figma file. **To confirm from Figma:** the neutral tag border, the icon sizes, and the dark-mode neutral status (see below). CSS: `assets/css/components/dga-tag.css`.

Tags label things: a category, a count, a property. Status tags show where an item stands (active, pending, expired). Neither is interactive.

## Markup

```html
<span class="dga-tag dga-tag--success">مقبول</span>
<span class="dga-tag dga-tag--info dga-tag--outline dga-tag--sm">قيد المراجعة</span>

<span class="dga-status dga-status--green">
  <span class="dga-status__dot" aria-hidden="true"></span>نشط
</span>
```

- The text carries the meaning; color only supports it (WCAG 1.4.1). Never use a colored tag or dot without a word.
- An icon-only tag needs an accessible name: `role="img" aria-label="مكتمل"` on the tag.
- In tables and lists, place the status tag in its own cell or line so screen readers read it with its row.

## Tag

| Size | Class | Height | Inline padding | Text | Icon |
| --- | --- | --- | --- | --- | --- |
| Medium | default | 32 | `spacing-lg` 12 | Text md / Medium | 18 |
| Small | `--sm` | 24 | 12 | Text xs / Medium | 14 |
| x Small | `--xs` | 20 | 12 | Text 2xs / Semibold | 10 |

Gap `spacing-xs` 4, radius `radius-sm` 4 (`--rounded`: `radius-full`). Icon-only (`--icon`): square, 32 / 24 / 20.

| Style | Filled (default): text / background / border | Outline (`--outline`): text / border |
| --- | --- | --- |
| Neutral | `tag-text-neutral` / `tag-background-neutral-light` / `border-neutral-secondary` | `tag-text-neutral` / `tag-border-neutral` |
| Success | `tag-text-success` / `tag-background-success-light` / `tag-border-success-light` | `tag-text-success` / `tag-border-success` |
| Info | `tag-text-info` / `tag-background-info-light` / `tag-border-info-light` | `tag-text-info` / `tag-border-info` |
| Warning | `tag-text-warning` / `tag-background-warning-light` / `tag-border-warning-light` | `tag-text-warning` / `tag-border-warning` |
| Error | `tag-text-error` / `tag-background-error-light` / `tag-border-error-light` | `tag-text-error` / `tag-border-error` |
| On color | `text-oncolor-primary` / `tag-background-on-color` / none | `text-oncolor-primary` / `tag-border-on-color` |

- Neutral filled border: `tag-border-neutral-light` in Foundations equals the background (Neutral/50), so the tag edge disappears. The generated CSS uses `border-neutral-secondary`, and so does this skill.
- Outlined warning: the generated CSS uses `tag-border-error`, which looks like a slip; this skill uses `tag-border-warning`.
- Dark mode: outlined tags use `text-success` / `text-info` / `text-warning` / `text-error` for both text and border. Foundations keeps the `tag-*` text and border colors dark, which gives 1.68–2.55:1 on the dark card. Filled tags keep their light background in dark mode and pass unchanged. See `references/accessibility-rtl.md#contrast`.

## Status Tag

| Size | Class | Height | Inline padding | Text |
| --- | --- | --- | --- | --- |
| Large | default | 32 | `spacing-xl` 16 | Text md / Medium |
| Medium | `--md` | 24 | `spacing-md` 8 | Text sm / Medium |
| Small | `--sm` | 20 | `spacing-md` 8 | Text 2xs / Medium |

Pill shape (`radius-full`), dot 10px, gap `spacing-md` 8.

| Variant | Background | Text | Dot |
| --- | --- | --- | --- |
| Subtle (default) | `tag-background-{color}-light` | `tag-text-{color}` | `tag-icon-{color}` (neutral: `tag-background-neutral`) |
| Inverted (`--inverted`) | `tag-background-{color}` | `text-oncolor-primary` | `tag-dot` (white 60%) |
| Ghost (`--ghost`) | none, no padding | `tag-text-neutral` | `tag-icon-{color}` |

Colors: `--neutral` (default), `--green` (success), `--blue` (info), `--yellow` (warning), `--red` (error).

Dark mode, neutral status (owner decision 2026-10-27): in Foundations `tag-background-neutral` is Primary/600 in dark mode, so a neutral status turned green and read as "active", and `tag-background-neutral-light` equals the card color, so the subtle pill disappeared. In dark mode the neutral status uses neutral Foundations tokens instead:

| Part | Foundations | Used in dark mode | Contrast |
| --- | --- | --- | --- |
| Dot | `tag-background-neutral` (green) | `icon-neutral` (Neutral/400) | 5.78 on the card |
| Subtle background | `tag-background-neutral-light` (= card) | `background-neutral-200` (Neutral/600) | text 6.69 |
| Inverted background | `tag-background-neutral` (green) | `background-neutral-300` (Neutral/500) | white text 4.78 |
