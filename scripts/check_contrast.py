#!/usr/bin/env python3
"""Check WCAG contrast for the text/background token pairs the components use.

Resolves assets/css/dga-tokens.css in light and dark mode, composites
translucent colors over their background, and prints a Markdown table.

Usage: python3 scripts/check_contrast.py [--markdown]
Exit code 1 if a pair marked "text" falls below 4.5:1 or a pair marked
"large"/"ui" falls below 3:1.
"""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "assets" / "css" / "dga-tokens.css"

# (foreground, background, kind). kind: text = 4.5:1, large = 3:1 (>= 24px or 19px bold), ui = 3:1 (borders, icons),
# An optional 4th item limits a pair to one mode ("light" or "dark") when the component only uses it there.
# decorative = reported only (WCAG 1.4.11 does not apply to borders that are not needed to identify a control).
PAIRS = [
    ("text-default", "background-white", "text"),
    ("text-default", "background-body", "text"),
    ("text-display", "background-card", "text"),
    ("text-primary-paragraph", "background-card", "text"),
    ("text-secondary-paragraph", "background-card", "text"),
    ("text-secondary-paragraph", "background-body", "text"),
    ("text-primary", "background-white", "text"),
    ("link-primary", "background-white", "text"),
    ("link-neutral", "background-white", "text"),
    ("text-success", "background-white", "text"),
    ("text-info", "background-white", "text"),
    ("text-warning", "background-white", "text"),
    ("text-error", "background-white", "text"),
    ("text-oncolor-primary", "button-background-primary-default", "text"),
    ("text-oncolor-primary", "button-background-primary-hovered", "text"),
    ("text-oncolor-primary", "button-background-primary-pressed", "text"),
    ("text-oncolor-primary", "button-background-danger-primary-default", "text"),
    ("text-oncolor-primary", "button-background-black-default", "text"),
    ("text-default", "button-background-neutral-default", "text"),
    ("button-background-primary-hovered", "background-card", "text"),
    ("button-background-primary-pressed", "background-card", "text"),
    ("button-background-primary-selected", "background-card", "text"),
    ("button-background-danger-primary-default", "background-card", "text"),
    ("text-error", "button-background-danger-secondary-default", "text"),
    ("text-oncolor-primary", "background-nav-header", "text"),
    ("link-oncolor", "background-nav-header", "text"),
    ("link-oncolor-hovered", "background-nav-header", "text"),
    ("text-oncolor-secondary", "background-nav-header", "text"),
    ("text-oncolor-primary", "background-sa-flag", "text"),
    ("tag-text-success", "tag-background-success-light", "text"),
    ("tag-text-info", "tag-background-info-light", "text"),
    ("tag-text-warning", "tag-background-warning-light", "text"),
    ("tag-text-error", "tag-background-error-light", "text"),
    ("tag-text-neutral", "tag-background-neutral-light", "text"),
    ("tag-text-success", "background-card", "text"),
    ("tag-border-success", "background-card", "ui"),
    ("tag-text-info", "background-card", "text"),
    ("tag-border-info", "background-card", "ui"),
    ("tag-text-warning", "background-card", "text"),
    ("tag-border-warning", "background-card", "ui"),
    ("tag-text-error", "background-card", "text"),
    ("tag-border-error", "background-card", "ui"),
    ("text-oncolor-primary", "tag-background-neutral", "text"),
    ("text-info", "background-info-50", "text"),
    ("icon-info", "background-info-25", "ui"),
    ("text-success", "background-success-50", "text"),
    ("icon-success", "background-success-25", "ui"),
    ("text-warning", "background-warning-50", "text"),
    ("icon-warning", "background-warning-25", "ui"),
    ("text-error", "background-error-50", "text"),
    ("icon-error", "background-error-25", "ui"),
    ("text-primary-paragraph", "background-neutral-50", "text"),
    ("text-default-disabled", "background-card", "text"),
    ("text-oncolor-primary", "button-background-primary-hovered", "text"),
    ("link-neutral", "background-neutral-100", "text"),
    ("link-neutral-hovered", "background-neutral-100", "text"),
    ("text-default", "background-neutral-100", "text"),
    ("link-oncolor", "background-sa-flag", "text"),
    ("link-oncolor-hovered", "background-sa-flag", "text"),
    ("text-default", "background-menu", "text"),
    ("link-primary", "background-card", "text"),
    ("link-primary-hovered", "background-card", "text"),
    ("link-primary-pressed", "background-card", "text"),
    ("link-primary-visited", "background-card", "text"),
    ("link-neutral-pressed", "background-card", "text"),
    ("link-neutral-visited", "background-card", "text"),
    ("link-oncolor-pressed", "background-nav-header", "text"),
    ("link-oncolor-visited", "background-nav-header", "text"),
    ("text-primary-sa-flag", "background-neutral-50", "large"),
    ("tag-text-neutral", "background-neutral-200", "text"),
    ("text-oncolor-primary", "background-neutral-300", "text", "dark"),
    ("icon-neutral", "background-card", "ui"),
    ("link-neutral-hovered", "background-card", "text"),
    ("text-default", "button-background-neutral-hovered", "text"),
    ("background-primary", "background-card", "ui"),
    ("text-display", "background-notification-white", "text"),
    ("text-oncolor-primary", "tag-background-success", "text"),
    ("text-oncolor-primary", "tag-background-info", "text"),
    ("text-oncolor-primary", "tag-background-warning", "text"),
    ("text-oncolor-primary", "tag-background-error", "text"),
    ("field-text-placeholder", "field-background-default", "text"),
    ("field-text-helper", "field-background-default", "text"),
    ("table-text-head", "table-background-header", "text"),
    ("field-border-default", "field-background-default", "ui"),
    ("field-border-error", "field-background-default", "ui"),
    ("field-border-error", "background-card", "text"),
    ("field-border-pressed", "field-background-default", "ui"),
    ("border-neutral-primary", "field-background-default", "ui"),
    ("control-border", "background-white", "ui"),
    ("control-border", "background-card", "ui"),
    ("control-primary-checked", "background-card", "ui"),
    ("control-neutral-checked", "background-white", "ui"),
    ("control-neutral-checked", "background-card", "ui"),
    ("border-neutral-primary", "background-white", "decorative"),
    ("icon-primary", "background-white", "ui"),
]


# Foundations pairs that fail AA and the Foundations token the components use instead.
# (foreground, background, mode) -> replacement foreground. The replacement must pass, or the check fails.
SUBSTITUTED = {
    ("link-primary", "background-white", "dark"): "text-primary",
    ("text-oncolor-secondary", "background-nav-header", "dark"): "colors-alpha-white-80",
    ("field-border-default", "field-background-default", "light"): "control-border",
    ("button-background-primary-hovered", "background-card", "dark"): "text-primary",
    ("button-background-primary-pressed", "background-card", "dark"): "link-primary-pressed",
    ("button-background-primary-selected", "background-card", "dark"): "icon-primary-400",
    ("button-background-danger-primary-default", "background-card", "dark"): "text-error",
    ("text-error", "button-background-danger-secondary-default", "dark"): "tag-text-error",
    ("field-border-error", "field-background-default", "dark"): "text-error",
    ("border-neutral-primary", "field-background-default", "light"): "control-border",
    ("control-neutral-checked", "background-white", "dark"): "control-border",
    ("control-neutral-checked", "background-card", "dark"): "icon-default",
    ("text-default-disabled", "background-card", "light"): "text-secondary-paragraph",
    ("link-neutral-hovered", "background-neutral-100", "light"): "link-neutral",
    ("link-oncolor-hovered", "background-sa-flag", "dark"): "link-oncolor",
    ("link-primary", "background-card", "dark"): "text-primary",
    ("link-primary-hovered", "background-card", "light"): "button-background-primary-hovered",
    ("link-primary-pressed", "background-card", "light"): "button-background-primary-pressed",
    ("link-primary-visited", "background-card", "dark"): "text-primary-sa-flag",
    ("link-neutral-pressed", "background-card", "light"): "link-neutral-hovered",
    ("link-neutral-pressed", "background-card", "dark"): "link-neutral-hovered",
    ("link-oncolor-pressed", "background-nav-header", "light"): "link-oncolor-hovered",
    ("link-oncolor-pressed", "background-nav-header", "dark"): "link-oncolor-hovered",
    ("tag-text-success", "background-card", "dark"): "text-success",
    ("tag-border-success", "background-card", "dark"): "text-success",
    ("tag-text-info", "background-card", "dark"): "text-info",
    ("tag-border-info", "background-card", "dark"): "text-info",
    ("tag-text-warning", "background-card", "dark"): "text-warning",
    ("tag-border-warning", "background-card", "dark"): "text-warning",
    ("tag-text-error", "background-card", "dark"): "text-error",
    ("tag-border-error", "background-card", "dark"): "text-error",
    ("field-border-error", "background-card", "dark"): "text-error",
}


def parse_blocks(css):
    root = dict(re.findall(r"(--dga-[\w-]+):\s*([^;]+);", css.split("@media")[0]))
    dark_src = css.split(':root[data-theme="dark"] {')[1].split("}")[0]
    dark = {**root, **dict(re.findall(r"(--dga-[\w-]+):\s*([^;]+);", dark_src))}
    return {"light": root, "dark": dark}


def resolve(env, name, depth=0):
    value = env["--dga-" + name] if not name.startswith("--") else env[name]
    m = re.fullmatch(r"var\((--dga-[\w-]+)\)", value.strip())
    if m:
        if depth > 30:
            raise ValueError("cycle at " + name)
        return resolve(env, m.group(1), depth + 1)
    return value.strip()


def rgba(hex_value):
    h = hex_value.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return r, g, b, a


def over(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(c):
    lin = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3]]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    envs = parse_blocks(CSS.read_text(encoding="utf-8"))
    page = {mode: rgba(resolve(env, "background-body")) for mode, env in envs.items()}
    rows, failures = [], 0
    for fg_name, bg_name, kind, *only in PAIRS:
        cells = []
        for mode, env in envs.items():
            if only and mode not in only:
                cells.append("—")
                continue
            bg = over(rgba(resolve(env, bg_name)), page[mode])
            fg = over(rgba(resolve(env, fg_name)), bg)
            r = ratio(fg, bg)
            need = {"text": 4.5, "decorative": 0}.get(kind, 3.0)
            sub = SUBSTITUTED.get((fg_name, bg_name, mode))
            if r >= need:
                cells.append(f"{r:.2f}")
            elif sub:
                r2 = ratio(over(rgba(resolve(env, sub)), bg), bg)
                failures += r2 < need
                cells.append(f"{r:.2f} → `{sub}` {r2:.2f}{'' if r2 >= need else ' ✗'}")
            else:
                failures += 1
                cells.append(f"{r:.2f} ✗")
        rows.append(f"| `{fg_name}` | `{bg_name}` | {kind} | {cells[0]} | {cells[1]} |")
    print("| Foreground | Background | Kind | Light | Dark |")
    print("| --- | --- | --- | --- | --- |")
    print("\n".join(rows))
    print(f"\n{failures} failing cell(s). Thresholds: text 4.5:1, large/ui 3:1 (WCAG 2.1 AA). "
          "`a → token b` means the Foundations pair fails and components use token b instead.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
