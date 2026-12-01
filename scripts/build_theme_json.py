#!/usr/bin/env python3
"""Build the WordPress theme.json for the dga block theme from the design tokens.

Every preset value is a reference to a --dga-* custom property from dga.css, not a copied hex or
pixel value. Dark mode and the tablet/mobile spacing therefore follow dga.css on their own, and the
editor shows the same values once dga.css is loaded there (functions.php does that).

Writes assets/templates/wordpress/theme/theme.json.

Usage: python3 scripts/build_theme_json.py [--check]
  --check  exit 1 if the file on disk differs from what would be generated.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS_CSS = ROOT / "assets" / "css" / "dga-tokens.css"
OUT = ROOT / "assets" / "templates" / "wordpress" / "theme" / "theme.json"

# (slug, label, token). Slugs become --wp--preset--color--<slug>; the editor shows the labels.
PALETTE = [
    ("primary", "الأساسي", "background-primary"),
    ("primary-light", "الأساسي الفاتح", "background-primary-50"),
    ("secondary", "الثانوي", "background-secondary"),
    ("secondary-light", "الثانوي الفاتح", "background-secondary-50"),
    ("tertiary", "الثالث", "background-tertiary"),
    ("tertiary-light", "الثالث الفاتح", "background-tertiary-50"),
    ("body", "خلفية الصفحة", "background-body"),
    ("surface", "خلفية بيضاء", "background-white"),
    ("surface-neutral", "خلفية محايدة", "background-neutral-50"),
    ("text", "النص", "text-default"),
    ("text-display", "العناوين", "text-display"),
    ("text-paragraph", "الفقرات", "text-primary-paragraph"),
    ("text-muted", "النص الثانوي", "text-secondary-paragraph"),
    ("text-on-color", "النص على اللون", "text-oncolor-primary"),
    ("border", "الحد", "border-neutral-primary"),
    ("success", "نجاح", "text-success"),
    ("success-light", "نجاح فاتح", "background-success-50"),
    ("info", "معلومة", "text-info"),
    ("info-light", "معلومة فاتح", "background-info-50"),
    ("warning", "تحذير", "text-warning"),
    ("warning-light", "تحذير فاتح", "background-warning-50"),
    ("error", "خطأ", "text-error"),
    ("error-light", "خطأ فاتح", "background-error-50"),
]

FONT_SIZES = [
    ("xs", "صغير جدًا", "text-xs"),
    ("sm", "صغير", "text-sm"),
    ("md", "متوسط", "text-md"),
    ("lg", "كبير", "text-lg"),
    ("xl", "كبير جدًا", "text-xl"),
    ("display-xs", "عنوان xs", "display-xs"),
    ("display-sm", "عنوان sm", "display-sm"),
    ("display-md", "عنوان md", "display-md"),
    ("display-lg", "عنوان lg", "display-lg"),
    ("display-xl", "عنوان xl", "display-xl"),
    ("display-2xl", "عنوان 2xl", "display-2xl"),
]

SPACING = ["xs", "sm", "md", "lg", "xl", "2xl", "3xl", "4xl", "5xl", "6xl", "7xl", "8xl"]
SHADOWS = ["xs", "sm", "md", "lg", "xl", "2xl"]


def var(name, defined):
    if name not in defined:
        sys.exit(f"token --dga-{name} is not in {TOKENS_CSS.relative_to(ROOT)}")
    return f"var(--dga-{name})"


def build():
    defined = set(re.findall(r"--dga-([a-z0-9-]+):", TOKENS_CSS.read_text(encoding="utf-8")))
    v = lambda n: var(n, defined)  # noqa: E731
    heading = lambda size: {  # noqa: E731
        "typography": {"fontSize": v(f"{size}-font-size"), "lineHeight": v(f"{size}-line-height")},
    }
    theme = {
        "$schema": "https://schemas.wp.org/wp/6.6/theme.json",
        "version": 3,
        "settings": {
            "appearanceTools": False,
            "useRootPaddingAwareAlignments": True,
            "color": {
                "custom": False, "customGradient": False, "customDuotone": False,
                "defaultPalette": False, "defaultGradients": False, "defaultDuotone": False,
                "gradients": [], "duotone": [],
                "palette": [{"slug": s, "name": n, "color": v(t)} for s, n, t in PALETTE],
            },
            "typography": {
                "customFontSize": False, "defaultFontSizes": False, "fluid": False,
                "dropCap": False, "fontStyle": False, "letterSpacing": False, "textDecoration": False,
                "fontFamilies": [{"slug": "dga-text", "name": "IBM Plex Sans Arabic", "fontFamily": v("font-family-text")}],
                "fontSizes": [{"slug": s, "name": n, "size": v(f"{t}-font-size")} for s, n, t in FONT_SIZES],
            },
            "spacing": {
                "customSpacingSize": False, "defaultSpacingSizes": False, "units": ["px", "rem", "%"],
                "padding": True, "margin": True, "blockGap": True,
                "spacingSizes": [{"slug": s, "name": s, "size": v(f"spacing-{s}")} for s in SPACING],
            },
            "shadow": {
                "defaultPresets": False,
                "presets": [{"slug": s, "name": s, "shadow": v(f"shadow-{s}")} for s in SHADOWS],
            },
            "border": {"radius": True, "color": True, "style": True, "width": True},
            "layout": {"contentSize": v("paragraph-max-width"), "wideSize": v("container-max-width-desktop")},
        },
        "styles": {
            "color": {"background": "var(--wp--preset--color--body)", "text": "var(--wp--preset--color--text)"},
            "typography": {
                "fontFamily": "var(--wp--preset--font-family--dga-text)",
                "fontSize": "var(--wp--preset--font-size--md)",
                "lineHeight": v("text-md-line-height"),
            },
            "spacing": {
                "blockGap": "var(--wp--preset--spacing--xl)",
                "padding": {"left": v("container-padding-desktop"), "right": v("container-padding-desktop"),
                            "top": "0", "bottom": "0"},
            },
            "elements": {
                "link": {
                    "color": {"text": v("link-primary")},
                    ":hover": {"color": {"text": v("link-primary-hovered")}},
                },
                "heading": {
                    "color": {"text": "var(--wp--preset--color--text-display)"},
                    "typography": {"fontWeight": v("font-weight-bold")},
                },
                "h1": heading("display-md"), "h2": heading("display-sm"), "h3": heading("display-xs"),
                "h4": heading("text-xl"), "h5": heading("text-lg"), "h6": heading("text-md"),
            },
            "blocks": {
                "core/paragraph": {"color": {"text": "var(--wp--preset--color--text-paragraph)"}},
            },
        },
        "templateParts": [
            {"name": "header", "title": "الترويسة", "area": "header"},
            {"name": "footer", "title": "التذييل", "area": "footer"},
        ],
    }
    return json.dumps(theme, ensure_ascii=False, indent=2) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit(f"{OUT.relative_to(ROOT)} is out of date: run scripts/build_theme_json.py")
        print("theme.json up to date")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
