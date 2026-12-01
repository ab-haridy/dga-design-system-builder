# Adapter: Angular

Tested with Angular 21.2 (standalone, zoneless, `@angular/build:application`, Vitest), with plain CSS and with Tailwind 4: `ng build` and `ng test`, then the built app in the browser.

## Files

| What | Where |
| --- | --- |
| CSS layer, fonts, demo page | `public/dga/` via `scripts/copy_assets.py PROJECT --dest public/dga --demo --no-js --apply` (add `--tailwind` with Tailwind 4) |
| Global styles | `angular.json` → `build.options.styles`: `["public/dga/css/dga.css", "src/styles.css"]` |
| `src/styles.css` | from `assets/templates/angular/styles.css` |
| Starter component (new project) | `src/app/app.ts`, `app.html`, `app.css`, `app.spec.ts` from `assets/templates/angular/` |
| `lang`, `dir`, title | `src/index.html`: `<html lang="ar" dir="rtl">` |
| Attribution | `src/index.html`: `scripts/attribution.py PROJECT --stack angular --apply` |

A project that `ng new` has just created is detected as `existing` (it has source files). When the user asked for a new project, treat it as new: replace the scaffold's `app.*` files with the templates.

## Wiring

```json
"styles": [
  "public/dga/css/dga.css",
  "src/styles.css"
]
```

- List `dga.css` in `styles`, first; do not `<link>` it from `index.html`. The builder resolves `url(../fonts/…)` and emits the fonts to `media/` with hashed names. The copies in `public/dga/fonts/` serve only the static demo page.
- Angular inlines critical CSS into `index.html`, `@font-face` rules included, so the page lists each font face twice in `document.fonts`. Each file still downloads once; this is expected.
- SCSS or Less projects keep the same entry: `dga.css` is plain CSS, listed before `src/styles.scss`.
- No `dga-header.js` (hence `--no-js`). The header's mobile menu is a signal in the component (see the template): `[class.is-open]`, `[attr.aria-expanded]`, Escape closes it and returns focus to the toggle.

## Components

- `dga-` classes are global, so they work in any component template regardless of view encapsulation. Write the markup from `references/components/*.md` as is.
- Component styles (`app.css`) use `var(--dga-…)` only, like the template.
- Wrappers, only when the project wants them: standalone components with the `dga-` prefix. Use an attribute selector on the native element for buttons and links (`button[dga-button]`, `a[dga-button]`) so the element keeps its semantics; element selectors (`<dga-alert>`) for composite components.
- Internal links in routed apps: `<a class="dga-btn dga-btn--primary" routerLink="/apply">`.
- Zoneless apps render signal changes on the next frame. In tests, `await fixture.whenStable()` after an action before reading the DOM (the template spec does).

## Tailwind

Only when the project already uses it (or the user asks). Tailwind 4 setup on Angular:

1. `npm i -D tailwindcss @tailwindcss/postcss postcss`
2. `.postcssrc.json`: `{ "plugins": { "@tailwindcss/postcss": {} } }`
3. `copy_assets.py` with `--tailwind`, then at the top of `src/styles.css`:

   ```css
   @import "tailwindcss";
   @import "../public/dga/css/dga-tailwind.css";
   ```

   `dga-tailwind.css` is the token mapping shared with the other stacks (`assets/css/dga-tailwind.css`).

Utilities then read the tokens and follow dark mode and screen size (`bg-dga-card`, `rounded-dga-md`). Preflight lives in a cascade layer and the `dga-` classes are unlayered, so components keep their styles. For any other token, write a CSS class that uses `var(--dga-…)`; never an arbitrary-value class.

Tailwind 3: the mapping from `dga-tailwind.css` in `tailwind.config` `theme.extend` with `var(--dga-…)` values.

## Existing project

- NgModule apps: the same `styles` wiring; wrapper components go in `declarations` or are imported as standalone.
- Projects without `public/` (Angular 16 and older): copy to `src/assets/dga` and list `src/assets/dga/css/dga.css` in `styles`. Not tested.
- Angular Material, PrimeNG or Bootstrap: report them as conflicts. Do not mix their components with `dga-` components on the same screen without the user's decision.

## Verify

`ng build` and `ng test --watch=false` pass. Serve `dist/<project>/browser/` (`python3 -m http.server`) and check `/` and `/dga/dga-demo.html` at 1280 and 390 px, light and dark: fonts from `/media/`, no failed requests, no console errors, no horizontal scroll, the mobile menu opens and closes, `<meta name="generator">` present.

## Troubleshooting

- `npm install` fails with `Cannot read properties of null (reading 'edgesOut')`: a bug in npm 10.9.x, not in the project. Install with `npx npm@11 install`, or update npm.
