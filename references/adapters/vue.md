# Adapter: Vue

Tested with Vue 3.5 on Vite 8 (`create-vue`, TypeScript, Vitest, ESLint), with plain CSS and with Tailwind 4: `npm run build` (type check included), `npm run lint` and `vitest run`, then `vite preview` in the browser.

## Files

| What | Where |
| --- | --- |
| CSS layer and fonts (bundled) | `src/assets/dga/` via `scripts/copy_assets.py PROJECT --dest src/assets/dga --no-js --apply` (add `--tailwind` with Tailwind 4) |
| Demo page (optional) | `public/dga/` via `scripts/copy_assets.py PROJECT --dest public/dga --demo --no-js --apply` |
| Entry | `src/main.ts` from `assets/templates/vue/main.ts` |
| Global styles | `src/assets/main.css` from `assets/templates/vue/main.css` |
| Starter component (new project) | `src/App.vue` and `src/__tests__/App.spec.ts` from `assets/templates/vue/` |
| `lang`, `dir`, title | `index.html`: `<html lang="ar" dir="rtl">` |
| Attribution | `index.html`: `scripts/attribution.py PROJECT --stack vue --apply` |

The layer lives under `src/`, not `public/`: Vite warns on every dev start when source code imports a file from `public/`. The demo page is a static file, so it keeps its own copy in `public/dga/`; delete that folder when the demo is no longer needed.

Scaffold non-interactively: `create-vue` asks for a project name when the target folder is not empty, and a folder with only `.git` counts as not empty. Create the app in a temporary folder (`npm create vue@latest tmp-app -- --typescript --vitest --eslint`), then move its files into the project folder. The scaffold needs Node 22.18+ or 24.12+: check `node -v` first and switch with nvm when it is older. On Apple silicon use an arm64 Node (`node -p process.arch` prints `arm64`): an x64 Node installs the wrong native packages and `vite build` fails.

A project that `create-vue` has just made is detected as `existing`. When the user asked for a new project, treat it as new: replace `App.vue`, `main.ts` and `assets/main.css`, and delete the scaffold's `components/` folder (with its test), `assets/base.css` and `assets/logo.svg`.

## Wiring

```ts
// src/main.ts
import './assets/dga/css/dga.css'   // first, so main.css can build on it
import './assets/main.css'
```

- Import `dga.css` from `main.ts`; do not `<link>` it in `index.html`. Vite resolves `url(../fonts/…)` and emits the fonts to `dist/assets/` with hashed names.
- `main.css` sets the body font and colors from tokens and makes `#app` a full-height column, so the footer stays at the bottom of short pages.
- No `dga-header.js` (hence `--no-js`). The header's mobile menu is a `ref` in the component (see the template): `:class="{ 'is-open': menuOpen }"`, `:aria-expanded`, Escape closes it and returns focus to the toggle.

## Components

- `dga-` classes are global, so they work in any SFC, scoped styles or not. Write the markup from `references/components/*.md` as is.
- Page layout goes in `<style scoped>` with `var(--dga-…)` only, like the template.
- Wrappers, only when the project wants them: SFCs named `DgaButton.vue`, `DgaAlert.vue`, rendering the native element (`<button>`, `<a>`) with the `dga-` classes and passing attributes through.
- Vue Router: `<RouterLink class="dga-btn dga-btn--primary" to="/apply">` keeps the classes.

## Tailwind

Only when the project already uses it (or the user asks). Tailwind 4 on Vite:

1. `npm i -D tailwindcss @tailwindcss/vite`, and add `tailwindcss()` to `plugins` in `vite.config.ts`.
2. `copy_assets.py` with `--tailwind`, then at the top of `src/assets/main.css`:

   ```css
   @import "tailwindcss";
   @import "./dga/css/dga-tailwind.css";
   ```

   `dga-tailwind.css` is the token mapping shared with the other stacks (`assets/css/dga-tailwind.css`).

Utilities then read the tokens and follow dark mode and screen size (`bg-dga-card`, `rounded-dga-md`). Preflight lives in a cascade layer and the `dga-` classes are unlayered, so components keep their styles. For any other token, write a CSS class that uses `var(--dga-…)`; never an arbitrary-value class.

Tailwind 3: the mapping from `dga-tailwind.css` in `tailwind.config` `theme.extend` with `var(--dga-…)` values.

## Existing project

- Find the entry that imports global CSS (`main.ts` or `main.js`) and import `dga.css` there, before the project's own styles.
- Vue CLI (webpack) projects: the same import from `src/main.js`; `index.html` is `public/index.html`. Not tested.
- Nuxt: add `~/assets/dga/css/dga.css` to `css` in `nuxt.config.ts`, and `htmlAttrs: { lang: 'ar', dir: 'rtl' }` under `app.head`. `attribution.py` reports Nuxt as manual; put the `generator` meta in `app.head.meta`. Not tested.
- Vuetify, Element Plus, PrimeVue or Bootstrap: report them as conflicts. Do not mix their components with `dga-` components on the same screen without the user's decision.

## Verify

`npm run build`, `npm run lint` and `npx vitest run` pass. The `create-vue` scaffold needs Node 22.18+ or 24.12+, and older Node fails in jsdom before any test runs. Then `npx vite preview` and check `/` and `/dga/dga-demo.html` at 1280 and 390 px, light and dark: fonts from `/assets/`, no failed requests, no console errors, no horizontal scroll, the mobile menu opens and closes, `<meta name="generator">` present.
