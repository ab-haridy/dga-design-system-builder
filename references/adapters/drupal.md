# Adapter: Drupal

A standalone theme (`base theme: false`) with Single Directory Components. Requires Drupal 10.3 or later, where SDC is part of core without enabling a module. Tested on Drupal 11.3 (PHP 8.3), site language Arabic.

## Files

| What | Where (inside the theme folder) |
| --- | --- |
| Theme starter | the whole folder, from `assets/templates/drupal/theme/` via `scripts/write_template.py` |
| CSS layer, fonts, header JS, demo page | `assets/dga/`, via `scripts/copy_assets.py THEME --dest assets/dga --demo --apply` |
| Library | `SLUG.libraries.yml`: `dga.css` (not aggregated, so its relative font URLs keep working), then `assets/dga-drupal.css`, then `dga-header.js` (deferred) |
| Drupal markup bridge | `assets/dga-drupal.css`: page layout, plain content links, teaser lists, form layout |
| Components (SDC) | `components/button`, `components/card`, `components/alert`: props match the dga classes |
| Blocks placed on install | `config/optional/block.block.SLUG_*.yml`: main menu, breadcrumb, messages, tabs, help, page title, main content |
| `DESIGN_SYSTEM.md`, `dga.config.json` | theme root, via `scripts/write_docs.py` |
| Attribution | `templates/html.html.twig`: `scripts/attribution.py THEME --stack drupal --apply` |

`THEME` is the theme folder (`web/themes/custom/SLUG`). `SLUG` is a machine name: lowercase letters, digits and underscores (`dga_site`). Drupal rejects hyphens.

## How Drupal output maps to dga

| Drupal | Template or hook | dga |
| --- | --- | --- |
| Page | `page.html.twig` | `.dga-header`, `<main class="dga-main">`, `.dga-footer`. The year comes from `'now'\|date('Y')` |
| Main menu block | `block--system-menu-block--main.html.twig`, `menu--main.html.twig` | `<nav class="dga-header__nav" id="dga-main-nav">`, top level links `.dga-header__item`, active trail `aria-current="page"` |
| Breadcrumb | `breadcrumb.html.twig` | `.dga-breadcrumb`, last item `aria-current="page"` |
| Pager | `pager.html.twig` | `.dga-pagination`, arrows mirrored in RTL by `dga.css` |
| Tabs (View/Edit, Log in/Reset password) | `menu-local-tasks.html.twig`, `hook_preprocess_menu_local_task` | small neutral `.dga-btn`, current tab `is-selected` + `aria-current` |
| Form element, label | `form-element.html.twig`, `form-element-label.html.twig` | `.dga-field`, `.dga-label`, required `*` with `aria-hidden`, description `.dga-helper-text`, errors `--error` |
| Text inputs, select, textarea | `hook_preprocess_input/select/textarea`, `input/select/textarea.html.twig` | `.dga-input` + `.dga-input__field` (`--select`, `--textarea`, `--error`) |
| Buttons | `hook_preprocess_input` | `.dga-btn`. The primary action (`#button_type: primary` or id `edit-submit`) stays primary, other buttons are `--secondary-outline` |
| Checkbox, radio | `hook_preprocess_input` | `.dga-checkbox`, `.dga-radio` |
| Regions | `region.html.twig` | no wrapper element. Do not render `content` to a string there: that breaks lazy-render placeholders |

Use the components in any template:

```twig
{{ include('SLUG:button', { label: 'تقديم الطلب', url: '/apply' }, with_context = false) }}
{{ include('SLUG:card', { title: 'خدمة', url: '/services/x', description: '…' }, with_context = false) }}
{% embed 'SLUG:alert' with { variant: 'warning', title: 'تنبيه' } only %}
  {% block text %}نص التنبيه.{% endblock %}
{% endembed %}
```

## New project

1. `write_template.py drupal/theme web/themes/custom/SLUG --set site_name="…" --set theme_slug=SLUG --apply`
2. `copy_assets.py web/themes/custom/SLUG --dest assets/dga --demo --apply`
3. `write_docs.py web/themes/custom/SLUG --stack drupal --mode new --dga-path assets/dga --demo-path assets/dga/dga-demo.html --apply`
4. `attribution.py web/themes/custom/SLUG --stack drupal --apply`, **after** step 1: rewriting the template replaces `html.html.twig`.
5. `drush theme:install SLUG -y && drush config:set system.theme default SLUG -y && drush cr`
6. For Arabic: install with `--locale=ar` or add the language (`drush language:add ar`) and make it the default. Drupal writes `lang` and `dir` on `<html>` from the language.
7. Verify (rule 7) on the front page, a node, a listing with a pager, `/user/login` (forms and tabs), a 404 and `assets/dga/dga-demo.html`.

After changing the `.theme` file or templates, run `drush cr`. With PHP OPcache, `.theme` changes can take up to `opcache.revalidate_freq` seconds (60 in the official Docker image) to show. Restart PHP to see them at once.

The blocks in `config/optional` stop Drupal from copying the default theme's blocks (search, account menu, "Powered by") into the new theme. Blocks the site needs beyond these are placed in the block layout as usual. Region names: `content` (first, so the default region), `primary_menu`, `breadcrumb`, `highlighted`, `help`, `footer_top`.

## Existing site

- Keep the user's theme. Add the dga library to its `*.libraries.yml` and its `libraries:` in `*.info.yml`, and copy `assets/dga/` into it.
- Map output gradually with the templates and hooks above, one group per phase (shell, menu, forms, pager), and clear the cache after each phase.
- Sub-themes of Olivero or Claro inherit their CSS. Report the visual conflicts. The cleaner path is a new standalone theme.
- The admin theme (Claro, Gin) stays as it is. The skill only changes the front-end theme.
- A theme without `templates/html.html.twig`: copy it from `core/modules/system/templates/` first, then run `attribution.py`.

## Not covered yet

- Sub-menus in the main menu (the template renders the top level only).
- Views exposed filters and table styles keep core markup, inside the dga form classes.
- Drupal 10.1–10.2: SDC needs the experimental `sdc` module there. Not tested.
