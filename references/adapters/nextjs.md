# Adapter: Next.js

Tested with Next.js 15.5 (app router, TypeScript, Tailwind 4): `next build` with lint and type checks, then `next start` in the browser.

## Files

| What | Where |
| --- | --- |
| CSS layer, fonts, header JS, demo page | `public/dga/` via `scripts/copy_assets.py PROJECT --dest public/dga --demo --tailwind --apply` (`--tailwind` only with Tailwind 4) |
| Root layout | `app/layout.tsx` from `assets/templates/nextjs/layout.tsx` (new project) or edited (existing) |
| Global styles | `app/globals.css` from `assets/templates/nextjs/globals.css` |
| Starter page | `app/page.tsx` from `assets/templates/nextjs/page.tsx` (new project only) |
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

`globals.css` keeps `@import "tailwindcss"` and imports `public/dga/css/dga-tailwind.css` right after it. That shared file (`assets/css/dga-tailwind.css`, the same for every stack) maps a small set of tokens with `@theme inline` (`bg-dga-card`, `text-dga-display`, `rounded-dga-md`, `font-sans`). Without Tailwind, drop both imports. Any other token works as an arbitrary value: `text-(length:--dga-text-xl-font-size)`, `p-(--dga-section-padding)`, `max-w-(--dga-container-max-width-desktop)`. Tokens switch with dark mode and screen size, so the utilities do too.

Tailwind's preflight lives in a cascade layer; the `dga-` component classes are unlayered, so they win without `!important`.

Tailwind 3: put the mapping from `dga-tailwind.css` in `tailwind.config` `theme.extend` with `var(--dga-…)` values.

## Pages router

- Import `dga.css` in `pages/_app.tsx`.
- `<html lang="ar" dir="rtl">` in `pages/_document.tsx` (`<Html lang="ar" dir="rtl">`).
- The attribution goes into `<Head>` of `_document` (the script does this).

## Components

Write them as JSX with `className`. Client interaction (a toggle, a counter) belongs in a `"use client"` component; the markup and classes stay the same as in `references/components/*.md`.

## Verify

`npm run build` passes (lint and types included), then `npx next start` and check `/` and `/dga/dga-demo.html` at 1280 and 390 px, in light and dark mode. The fonts should come from `/_next/static/media/`, and the `<meta name="generator">` should be present.
