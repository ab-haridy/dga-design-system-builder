---
name: dga-design-system-builder
description: Builds the Saudi Digital Government Authority (DGA) "Platforms Code" (كود المنصات) design system into a web project — tokens, Arabic fonts, RTL, light/dark themes and accessible components — for plain HTML, Angular, Next.js or Vue (WordPress and Drupal are coming soon). New project: lays the foundation and a demo page. Existing project: audits it read-only, reports every change, and waits for approval before editing. Use when the user asks to apply DGA / Platforms Code / الهوية الرقمية الحكومية / كود المنصات / نظام التصميم الحكومي to a site, to make a government site DGA-compliant, or to set up a DGA design system in a project.
---

# DGA design system builder

Builds the Platforms Code design system (Digital Government Authority, Saudi Arabia) into the user's project, in the project's own stack. Everything ships as plain CSS custom properties, CSS classes prefixed `dga-`, self-hosted fonts and native HTML. No third-party runtime libraries.

## Fixed rules

1. **Prefix `dga-`** on every class, CSS variable (`--dga-*`), file and JS hook the skill adds. Never invent another prefix.
2. **Existing projects: no edits before approval.** Detect, scan and report first (read-only). Change files only after the user approves the report, then only the approved phases.
3. **Platforms Code is the governing standard.** Values come from `references/tokens.json` (exported from the official Foundations file). Do not invent colors, sizes or radii. Where a Foundations value fails WCAG 2.1 AA, use the substitution listed in `references/accessibility-rtl.md#contrast`.
4. **Native HTML first.** `<button>`, `<a>`, `<details>`, `<dialog>`, `<select>`, `<input>`. Add first-party JS only where HTML cannot do the job, and keep the page working without it.
5. **RTL and Arabic by default:** `<html lang="ar" dir="rtl">`, logical CSS properties only, IBM Plex Sans Arabic self-hosted.
6. **Attribution:** every project gets the `<head>` attribution and `dga.config.json`, written by `scripts/attribution.py` (see `references/attribution.md`). It names this skill and the DGA standard only.
7. **Verify before saying done:** the project builds, the demo page renders at 1280px and 390px in light and dark mode without horizontal scroll, and `scripts/check_contrast.py` passes.
8. **No bracket or arbitrary-value classes** in any code the skill writes: no `w-[240px]`, `[grid-template-columns:…]`, `p-(--dga-…)` or `text-(length:…)`. Use a mapped utility, a `dga-` class, or a class in a CSS/CSS-module file that reads `var(--dga-…)`. This applies even when the project already uses arbitrary values.

## Workflow

### 1. Detect

```bash
python3 SKILL_DIR/scripts/detect_stack.py PROJECT
```

- `stack` set and `ambiguous` false: confirm it with the user in one line and continue.
- `ambiguous` true or `stack` null: ask which stack to target (HTML, Angular, Next.js, Vue).
- WordPress or Drupal: tell the user support is coming soon, and do not change the project.
- `installed` not null: the skill ran here before. Go to **Upgrade**.
- `project` decides the path: `new` → **New project**, `existing` → **Existing project**.
- Note `tailwind` and `css_frameworks`: they change how tokens are wired and what can conflict.

### 2a. New project

1. Scaffold the stack's minimal app only if the folder is empty and the user wants it; otherwise use what is there.
2. Copy the CSS layer and fonts as the stack adapter says: `assets/css/dga.css` (fonts + tokens + components) and `assets/fonts/`.
3. Wire tokens into the stack (Tailwind theme, `theme.json`, SCSS) per the adapter.
4. Add the component markup or wrappers the project needs, from `references/components/*.md`.
5. Add the demo page (`assets/demo/` content, in the stack's page format).
6. Write `DESIGN_SYSTEM.md` and `dga.config.json` from `assets/templates/`, then run `scripts/attribution.py PROJECT --stack STACK --apply`.
7. Build and verify (rule 7). Report what was added.

### 2b. Existing project

1. **Scan, read-only.** Run `scripts/scan_project.py PROJECT`, then follow `references/audit-checklist.md` for what it cannot see. Record colors, fonts, components, CSS frameworks, direction and the attribution dry run (`scripts/attribution.py PROJECT --stack STACK`).
2. **Report.** Fill `references/report-template.md`: the files to add or change and why, a color mapping table, conflicts, risks, phases, and what will not change.
3. **Ask.** Present the report and ask the user to approve all phases, some phases, or none. Do not touch the project until they answer.
4. **Apply** the approved phases one at a time. After each phase build the project and stop on failure.
5. **Verify** (rule 7) and update `DESIGN_SYSTEM.md` and `dga.config.json`.

### 2c. Upgrade

Compare `installed.generatorVersion` and `installed.tokensVersion` with `VERSION`. Report only the differences (changed tokens, changed component CSS, new components) in the report format, ask, then apply.

## Stack adapters

Read only the adapter for the target stack: `references/adapters/<stack>.md` (`html`, `angular`, `nextjs`, `vue`). Each gives file locations, token wiring, component form, demo page and the attribution spot.

## Reference files

| File | Read when |
| --- | --- |
| `references/tokens.json` | You need a token value or name. CSS names are in `$extensions.dga.css`. |
| `references/components/*.md` | Adding a component: markup, classes, states and accessibility notes. |
| `references/accessibility-rtl.md` | Choosing colors, handling RTL, focus, motion. Holds every contrast substitution. |
| `references/compliance.md` | Explaining where a value comes from or why it differs from Foundations. |
| `references/attribution.md` | Placing the `<head>` attribution. |
| `references/audit-checklist.md`, `references/report-template.md` | Existing projects. |

## Scripts

| Script | Purpose |
| --- | --- |
| `scripts/detect_stack.py PROJECT` | Stack, version, new or existing, Tailwind, CSS frameworks, previous install. Read-only. |
| `scripts/scan_project.py PROJECT` | Existing project: colors with their closest token (ΔE2000), fonts, sizes, RTL breakers, components, conflicts. Read-only. |
| `scripts/attribution.py PROJECT --stack S [--apply]` | `<head>` attribution; dry run unless `--apply`. |
| `scripts/check_contrast.py` | WCAG check of every token pair the components use, in both themes. |
| `scripts/build_tokens.py [--check]` | Rebuild `tokens.json` and `dga-tokens.css` from `source/foundations/`. |
| `scripts/build_css.py [--check]` | Rebuild `dga-components.css` and `dga.css`. |

`SKILL_DIR` is the folder that contains this file.
