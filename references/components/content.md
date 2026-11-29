# Link, Divider, Avatar and Quote

Source: Platforms Code components file, pages "Link", "Divider", "Avatar" and "Quote". Values come from the generated CSS of the same Figma file. **To confirm from Figma:** the quote's Small size (the generated CSS has one size; `--sm` here is a scaled-down proposal), the avatar background, and the quote mark position. CSS: `assets/css/components/dga-content.css`.

## Link

```html
<a class="dga-link" href="/services">جميع الخدمات <svg class="dga-link__icon--directional" aria-hidden="true">…</svg></a>
<p>راجع <a class="dga-link dga-link--inline" href="/guide">دليل الخدمة</a> قبل التقديم.</p>
```

| | Primary (default) | Neutral (`--neutral`) | On color (`--on-color`) |
| --- | --- | --- | --- |
| Rest | `link-primary` (dark: `text-primary`*) | `link-neutral` | `link-oncolor` |
| Hover (+ underline) | `button-background-primary-hovered`* (dark: `link-primary-hovered`) | `link-neutral-hovered` | `link-oncolor-hovered` |
| Pressed | `button-background-primary-pressed`* (dark: `link-primary-pressed`) | `link-neutral-hovered`* | `link-oncolor-hovered`* |
| Visited | `link-primary-visited` (dark: `text-primary-sa-flag`*) | `link-neutral-visited` | `link-oncolor-visited` |
| Focus | 2px `border-black` outline | same | 2px `border-white` outline |
| Disabled (`aria-disabled`, no `href`) | `text-default-disabled` | same | `link-oncolor-disabled` |

- Sizes: Text md (default), `--sm` Text sm. Icon 20 / 16, gap `link-md-gap` 8 / `link-sm-gap` 4.
- `--inline` for links inside a sentence: always underlined, inherits the text size. A link that differs from the surrounding text only by color fails WCAG 1.4.1.
- Stand-alone links (lists, cards, "see all") are underlined on hover only, as in Figma.
- Arrows and chevrons get `dga-link__icon--directional` so they mirror in RTL.

\* Foundations values that fail AA, replaced with other Foundations tokens. See `references/accessibility-rtl.md#contrast` for the ratios.

## Divider

```html
<hr class="dga-divider">
<hr class="dga-divider dga-divider--vertical" aria-orientation="vertical">
```

| Color | Class | Token |
| --- | --- | --- |
| Neutral | default | `border-neutral-primary` |
| Primary | `--primary` | `border-primary` |
| White | `--white` | `border-white` |
| Alpha white (on brand or dark backgrounds) | `--alpha-white` | `alpha-white-30` |

1px. Horizontal fills the inline size; `--vertical` fills the block size of a flex row. Use `<hr>` when the line separates sections; for a purely visual line inside a component use a `<span class="dga-divider" aria-hidden="true">`.

## Avatar

```html
<span class="dga-avatar dga-avatar--48"><img src="/u/42.jpg" alt="سارة العتيبي"></span>
<span class="dga-avatar" role="img" aria-label="سارة العتيبي">س</span>
<span class="dga-avatar-group" role="group" aria-label="4 مشاركين">
  <span class="dga-avatar" aria-hidden="true">س</span> …
</span>
```

| Size | Class | Initials text |
| --- | --- | --- |
| 24 | `--24` | Text 2xs / Bold |
| 32 | `--32` | Text xs / Semibold |
| 40 | default | Text sm / Semibold |
| 48 | `--48` | Text md / Medium |
| 64 | `--64` | Text xl / Medium |
| 80 | `--80` | Display sm / Regular |
| 120 | `--120` | Display md / Regular, 4px ring |

- Circle (`radius-full`), or `--square` (`radius-md` 8). 2px `border-white` ring, so stacked avatars stay separate. `--border` adds a 1px `alpha-black-20` inner line for light photos.
- Background `button-background-neutral-default`, initials `text-default`, icon `icon-neutral` at 80% of the size.
- Types: image (`<img alt>`), initials (`role="img"` + `aria-label` with the full name), icon.
- Group: overlaps by a quarter of the size (Figma "Stacked"); `--spaced` for the non-stacked variant. Label the group with the count.

## Quote

```html
<figure class="dga-quote dga-quote--filled">
  <blockquote>
    <p class="dga-quote__title">خدمة سهلة وسريعة</p>
    <p class="dga-quote__text">أنجزت التجديد من الجوال في أقل من عشر دقائق.</p>
  </blockquote>
  <figcaption>
    <span class="dga-avatar dga-avatar--48" aria-hidden="true">ع</span>
    <span class="dga-quote__author"><cite class="dga-quote__name">عبدالرحمن</cite><span class="dga-quote__role">مستفيد من الخدمة</span></span>
  </figcaption>
</figure>
```

| Part | Value |
| --- | --- |
| Container | padding `spacing-2xl` 20, gap `spacing-6xl` 48, radius `radius-lg` 16; `--filled`: `background-neutral-50` (Figma "White Background") |
| Quote mark | decorative `”` (CSS only), 128px, `text-primary-sa-flag`, at the inline start |
| Title | Display xs / Medium, `text-default` |
| Text | Text xl / Regular, `text-primary-paragraph` |
| Author name | Text xl / Medium, `text-default` |
| Author role | Text lg / Regular, `text-primary-paragraph` |
| Small (`--sm`) | gap 24, mark 88px, title Text lg, text and name Text md, role Text sm (proposal, to confirm) |
