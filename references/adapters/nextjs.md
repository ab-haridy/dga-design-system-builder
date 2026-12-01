# Adapter: Next.js

Tested with Next.js 15.5 (app router, TypeScript, Tailwind 4): `next build` with lint and type checks, then `next start` in the browser.

## Files

| What | Where |
| --- | --- |
| CSS layer, fonts, header JS, demo page | `public/dga/` via `scripts/copy_assets.py PROJECT --dest public/dga --demo --tailwind --apply` (`--tailwind` only with Tailwind 4) |
| Root layout | `app/layout.tsx` from `assets/templates/nextjs/layout.tsx` (new project) or edited (existing) |
| Global styles | `app/globals.css` from `assets/templates/nextjs/globals.css` |
| Starter page | `app/page.tsx` and `app/page.module.css` from `assets/templates/nextjs/` (new project only) |
| Attribution | `metadata.generator` in `app/layout.tsx`: `scripts/attribution.py PROJECT --stack nextjs --apply` |

With a `src/` folder, the same files live under `src/app/`; the import becomes `../../public/dga/css/dga.css`.

## Wiring (app router)

```tsx
// app/layout.tsx
import Script from "next/script";
import "../public/dga/css/dga.css";   // first: imported, so Next bundles the fonts with hashed names
import "./globals.css";

export default function RootLayout({ children }) {
  return (
    <html lang="ar" dir="rtl">
      <body>
        {children}
        <Script src="/dga/js/dga-header.js" strategy="afterInteractive" />
      </body>
    </html>
  );
}
```

- Import `dga.css` from the project; do not `<link>` it from `/public`. The CSS loader resolves `url(../fonts/…)` and fingerprints the fonts. The copies in `public/dga/fonts/` serve only the static demo page.
- Remove `next/font` fonts that the scaffold adds (Geist) and the body `font-family` in `globals.css`; the body uses `var(--dga-font-family-text)`.
- Only add the header `<Script>` when the layout renders `.dga-header`.
- Internal links use `<Link>` from `next/link`; `dga-` classes work on it unchanged (`<Link className="dga-btn dga-btn--primary" href="/apply">`). `next build` fails on `<a href="/">` (rule `no-html-link-for-pages`).
- `dir` comes from the layout. For an English route group, give it its own layout with `lang="en" dir="ltr"`.

## Tailwind

`globals.css` keeps `@import "tailwindcss"` and imports `public/dga/css/dga-tailwind.css` right after it. That shared file (`assets/css/dga-tailwind.css`, the same for every stack) maps a small set of tokens with `@theme inline` (`bg-dga-card`, `text-dga-display`, `rounded-dga-md`, `font-sans`). Without Tailwind, drop both imports. For any other token, write a class in a CSS module that uses `var(--dga-…)`; never an arbitrary-value class. Tokens switch with dark mode and screen size, so the mapped utilities and module classes do too.

Tailwind's preflight lives in a cascade layer; the `dga-` component classes are unlayered, so they win without `!important`.

Tailwind 3: put the mapping from `dga-tailwind.css` in `tailwind.config` `theme.extend` with `var(--dga-…)` values.

## Pages router

- Import `dga.css` in `pages/_app.tsx`.
- `<html lang="ar" dir="rtl">` in `pages/_document.tsx` (`<Html lang="ar" dir="rtl">`).
- The attribution goes into `<Head>` of `_document` (the script does this).

## shadcn/ui

`components.json` in the project root means shadcn/ui. Its components read colors as `hsl(var(--primary))` (HSL numbers wrapped by Tailwind), while dga tokens are complete colors, so a dga token cannot go inside `--primary`. Point the Tailwind colors at the tokens instead. Every shadcn component then follows the design system, light and dark, without editing its file.

Tailwind 3, `tailwind.config.js`:

```js
colors: {
  border: 'var(--dga-border-neutral-primary)',
  input: 'var(--dga-border-neutral-primary)',
  ring: 'var(--dga-border-black)',
  background: 'var(--dga-background-body)',
  foreground: 'var(--dga-text-default)',
  primary: { DEFAULT: 'var(--dga-button-background-primary-default)', foreground: 'var(--dga-text-oncolor-primary)' },
  secondary: { DEFAULT: 'var(--dga-background-neutral-100)', foreground: 'var(--dga-text-default)' },
  destructive: { DEFAULT: 'var(--dga-button-background-danger-primary-default)', foreground: 'var(--dga-text-oncolor-primary)' },
  muted: { DEFAULT: 'var(--dga-background-neutral-50)', foreground: 'var(--dga-text-secondary-paragraph)' },
  accent: { DEFAULT: 'var(--dga-background-primary-50)', foreground: 'var(--dga-text-primary)' },
  popover: { DEFAULT: 'var(--dga-background-card)', foreground: 'var(--dga-text-default)' },
  card: { DEFAULT: 'var(--dga-background-card)', foreground: 'var(--dga-text-default)' },
},
borderRadius: { lg: 'var(--dga-radius-lg)', md: 'var(--dga-radius-md)', sm: 'var(--dga-radius-sm)' },
fontFamily: { sans: ['var(--dga-font-family-text)'] },
```

- Opacity modifiers (`bg-primary/50`) stop working with plain `var()` colors in Tailwind 3. Search for `/[0-9]` after a color utility and replace those uses with a dga token or `color-mix()` in a CSS class.
- shadcn's dark mode switches on the `.dark` class; dga switches on `data-theme="dark"` (and the OS setting). When the project has a theme toggle, set both, or move the toggle to `data-theme`.
- Leave the old `--primary` … variables in place until no file reads them, then delete them in a later phase.
- Tailwind 4 projects use `dga-tailwind.css` (see Tailwind above): map shadcn's `--color-*` theme variables to the same tokens there.

## Components

Write them as JSX with `className`. Client interaction (a toggle, a counter) belongs in a `"use client"` component; the markup and classes stay the same as in `references/components/*.md`.

## Verify

`npm run build` passes (lint and types included), then `npx next start` and check `/` and `/dga/dga-demo.html` at 1280 and 390 px, in light and dark mode. The fonts should come from `/_next/static/media/`, and the `<meta name="generator">` should be present.
