# DGA design system builder

A Claude Code skill that builds the Saudi Digital Government Authority (DGA) **Platforms Code** design system (كود المنصات) into a web project, in the project's own stack.

مهارة لـ Claude Code تبني نظام التصميم «كود المنصات» الصادر عن هيئة الحكومة الرقمية داخل مشروع الويب: المتغيرات التصميمية، والخطوط العربية، والاتجاه من اليمين إلى اليسار، والوضعان الفاتح والداكن، ومكونات تراعي إمكانية الوصول.

> This is an independent project. It is not published or endorsed by the Digital Government Authority, and using it does not by itself make a site compliant. Read the [disclaimer and sources](DISCLAIMER.md) — [إخلاء المسؤولية والمصادر](DISCLAIMER.md).

## What you get

- Design tokens as CSS custom properties (`--dga-*`), with light and dark themes
- IBM Plex Sans Arabic and IBM Plex Sans, self-hosted
- Arabic and right-to-left by default, using logical CSS properties
- Components built on native HTML with `dga-` classes
- No third-party runtime libraries

## Supported stacks

| Stack | Adapter | Tailwind 4 |
| --- | --- | --- |
| Plain HTML | [html.md](references/adapters/html.md) | — |
| Next.js | [nextjs.md](references/adapters/nextjs.md) | Supported |
| Angular | [angular.md](references/adapters/angular.md) | Supported |
| Vue | [vue.md](references/adapters/vue.md) | Supported |
| WordPress (block theme 6.6+, classic theme) | [wordpress.md](references/adapters/wordpress.md) | — |
| Drupal 10.3+ (theme with Single Directory Components) | [drupal.md](references/adapters/drupal.md) | — |

## Installation

Requires [Claude Code](https://claude.com/claude-code) and Python 3. The scripts use only the standard library.

```bash
git clone https://github.com/ab-haridy/dga-design-system-builder.git ~/.claude/skills/dga-design-system-builder
```

## Usage

Open your project in Claude Code and ask, for example:

- "Apply the DGA design system to this project"
- «طبّق كود المنصات على هذا الموقع»

What happens depends on the project:

| Project | Behavior |
| --- | --- |
| New | Adds the CSS layer, fonts and a demo page, then builds and verifies. |
| Existing | Scans read-only and reports every proposed change. Nothing is edited until you approve, and only the approved phases are applied. |
| Previously installed | Compares versions, reports the differences and asks before applying them. |

Each project also gets a `DESIGN_SYSTEM.md`, a `dga.config.json` and a short [attribution](references/attribution.md) in `<head>`.

### Attribution

A project built or updated with this skill names this repository in four places: the `<head>` comment and `<meta name="generator">` (the `generator` metadata in Next.js), `DESIGN_SYSTEM.md`, `dga.config.json`, and the notice at the top of `dga.css`. Keep them: they are how the next developer finds the source and the upgrade path, and the MIT license asks that the notice stay with copies of the code.

أي مشروع يُبنى بهذه المهارة أو يُحدَّث بها يذكر هذا المستودع في أربعة مواضع: التعليق و`<meta name="generator">` في `<head>`، و`DESIGN_SYSTEM.md`، و`dga.config.json`، وتنبيه أعلى `dga.css`. أبقِها في المشروع.

## Components

| Group | Includes | Reference |
| --- | --- | --- |
| Button | Button, icon button | [button.md](references/components/button.md) |
| Card | Default, expandable, selectable | [card.md](references/components/card.md) |
| Form fields | Text input, textarea, select, label, helper text | [text-input.md](references/components/text-input.md) |
| Choice | Checkbox, radio, switch | [choice.md](references/components/choice.md) |
| Tags | Tag, status tag | [tag.md](references/components/tag.md) |
| Messages | Inline alert, notification | [alert.md](references/components/alert.md) |
| Navigation | Breadcrumb, pagination, accordion | [navigation.md](references/components/navigation.md) |
| Content | Link, divider, avatar, quote | [content.md](references/components/content.md) |
| Shell | Navigation header, footer | [shell.md](references/components/shell.md) |

Some component details still need to be confirmed against the official Figma file. Each reference lists them under **To confirm from Figma**.

To preview without installing anything into a project, open the pages in [assets/demo/](assets/demo/) in a browser.

## Accessibility and compliance

Three color pairs in the published Foundations fail WCAG 2.1 AA. The tokens stay as published, and components use another Foundations token in those places. See [accessibility and RTL](references/accessibility-rtl.md#contrast) and the [compliance record](references/compliance.md), which states where every value comes from.

## Development

| Task | Command |
| --- | --- |
| Run the tests | `python3 -m unittest discover -s tests` |
| Rebuild tokens from `source/foundations/` | `python3 scripts/build_tokens.py` |
| Rebuild the CSS bundles | `python3 scripts/build_css.py` |
| Check that generated files are current | add `--check` to either build command |
| Check color contrast | `python3 scripts/check_contrast.py` |

Edit the source files, not the generated ones: `references/tokens.json`, `dga-tokens.css`, `dga-components.css` and `dga.css` are all built by these scripts.

The full workflow and rules are in [SKILL.md](SKILL.md).

## License

The code is released under the [MIT License](LICENSE). The design values belong to the DGA's Platforms Code, and the fonts are under the SIL Open Font License 1.1. See [third-party notices](THIRD_PARTY_NOTICES.md).
