# UI Shell: Nav Header and Footer

Source: Platforms Code components file, pages "UI Shell - Nav Header" and "UI Shell - Footer". Values come from the generated CSS of the same Figma file. **To confirm from Figma:** the mobile menu layout, the sub-menu (mega menu), the "Dark green" header background, and footer logo sizes. CSS: `assets/css/components/dga-shell.css`. JS: `assets/js/dga-header.js` (mobile menu only, no dependencies). Demo: `assets/demo/shell.html`.

## Nav Header

```html
<header class="dga-header dga-header--divider">
  <div class="dga-header__inner">
    <a class="dga-header__logo" href="/"><img src="/logo.svg" alt="اسم الجهة — الصفحة الرئيسية"></a>
    <nav class="dga-header__nav" id="main-nav" aria-label="القائمة الرئيسية">
      <ul>
        <li><a class="dga-header__item" href="/" aria-current="page">الرئيسية</a></li>
        <li><a class="dga-header__item" href="/services">الخدمات</a></li>
      </ul>
    </nav>
    <ul class="dga-header__actions">
      <li><a class="dga-header__item dga-header__item--icon" href="/search" aria-label="بحث"><svg aria-hidden="true">…</svg></a></li>
      <li><a class="dga-header__item" href="/en" lang="en"><svg aria-hidden="true">…</svg><span class="dga-header__label">English</span></a></li>
      <li><button class="dga-header__item dga-header__item--icon dga-header__toggle" type="button"
                  aria-expanded="false" aria-controls="main-nav" aria-label="القائمة" hidden><svg aria-hidden="true">…</svg></button></li>
    </ul>
  </div>
</header>
<script src="/assets/js/dga-header.js" defer></script>
```

| Part | Value |
| --- | --- |
| Bar | `background-menu`, min height 72; `--divider`: 1px `background-neutral-300` bottom line |
| Container | max width `container-max-width-desktop` 1280, inline padding `container-padding-desktop` 32 (mobile 16); `--full`: no max width |
| Logo | 40px high; the link's accessible name says where it goes |
| Item | 72 high, padding `spacing-md` 8 / `spacing-3xl` 24, gap 4, Text md, `text-default`; icon 24 |
| Item bar | 8px rounded bar at the bottom edge: hover `background-neutral-400`, pressed `background-neutral-800` |
| Hover / pressed | `button-background-neutral-hovered` / `-pressed` |
| Current page | `aria-current="page"`: `button-background-primary-default`, `text-oncolor-primary`, bar `background-primary-400` |
| Focus | 2px inside `border-black` |
| Icon-only action | `--icon`: padding 16; needs `aria-label` |
| Icon above label | `--top`: column layout, Text xs |

Below 960px (Figma breakpoints: <600, 600–960, >960):
- With `dga-header.js`, the menu folds behind the toggle button, which updates `aria-expanded`. Escape closes the menu and returns focus to the button.
- Without JS, the toggle stays hidden and the menu links show as a stacked list under the bar, so navigation always works.
- Action labels become visually hidden; the icons stay, and the label is still announced.

Sub-menus (mega menu, Figma "Nav Header Sub-Menu") need JS for open/close and focus handling; they are not part of this layer yet.

## Footer

```html
<footer class="dga-footer">
  <div class="dga-footer__inner">
    <div class="dga-footer__columns">
      <section class="dga-footer__column" aria-labelledby="f-about">
        <h2 class="dga-footer__title" id="f-about">عن الجهة</h2>
        <ul><li><a href="/about">من نحن</a></li></ul>
      </section>
    </div>
    <div class="dga-footer__bottom">
      <div class="dga-footer__meta">
        <ul class="dga-footer__links"><li><a href="/privacy">سياسة الخصوصية</a></li></ul>
        <p class="dga-footer__copyright">جميع الحقوق محفوظة © 2026</p>
      </div>
      <div class="dga-footer__logos"><img src="/logo.svg" alt="اسم الجهة"></div>
    </div>
  </div>
</footer>
```

| Part | Default | Brand (`--brand`, Figma "Dark green") |
| --- | --- | --- |
| Background | `background-neutral-100` | `background-sa-flag` |
| Text and titles | `text-default` | `text-oncolor-primary` |
| Links | `link-neutral`, underline on hover* | `link-oncolor`, hover `link-oncolor-hovered` (dark: `link-oncolor`*), underline on hover |
| Rules | `border-neutral-primary` | `border-oncolor-transparent-30` |
| Focus | 2px `border-black` | 2px `border-white` |

- Columns: flexible, at least 180px, gap `spacing-3xl` 24; title Text lg / Semibold with a bottom rule. On screens ≤ 599px: two columns, title Text md, bottom row centered.
- Bottom row: legal links (Text sm, gap 16), copyright (Text sm), logos (48px high), social links (40 × 40 outlined squares, each with `aria-label`).

\* Foundations hover colors that fail AA on the footer backgrounds: `link-neutral-hovered` 4.34:1 on `background-neutral-100`, `link-oncolor-hovered` 3.64:1 on the dark-mode brand footer. Hover keeps the rest color and adds the underline. See `references/accessibility-rtl.md#contrast`.

## Skip link

The first element in `<body>`, before the header. Hidden until it gets keyboard focus (WCAG 2.4.1).

```html
<a class="dga-skip-link" href="#main">تخطَّ إلى المحتوى</a>
<header class="dga-header">…</header>
<main id="main" tabindex="-1">…</main>
```

- `tabindex="-1"` on `<main>` lets the browser move focus there, so the next Tab continues from the content.
- WordPress block themes get a skip link from core; do not add a second one.
- `.dga-visually-hidden` hides text visually and keeps it for screen readers (an icon button's label, a table caption).
