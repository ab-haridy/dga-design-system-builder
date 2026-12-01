#!/usr/bin/env python3
"""Scan an existing project for the audit, read-only.

Collects what references/audit-checklist.md asks for and can be found in source files:
  colors          every hard-coded color (hex, rgb(), hsl(), named), its uses, and the closest Foundations
                  token by CIEDE2000: "exact" (same hex), "approximate" (ΔE <= 10) or "none"
  css_variables   custom properties the project defines
  fonts           font families, @font-face, Google Fonts links, next/font imports
  font_sizes      font-size values, mapped to the Platforms Code text styles
  direction       lang and dir on <html>, and physical properties that break RTL
  breakpoints     media query widths
  components      class names that look like buttons, cards, navigation, forms… with their use counts
  conflicts       global element selectors, !important, existing dark mode
  accessibility   focus outlines removed, <img> without alt

Files the skill installed (anything under a "dga" folder, dga.config.json, DESIGN_SYSTEM.md) are skipped,
so an upgrade scan sees only the project's own code.

Usage: python3 scripts/scan_project.py PROJECT [--max-locations N]
Prints JSON. Opens files for reading only; never writes to the project.
"""
import argparse
import colorsys
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TOKENS = SKILL / "references" / "tokens.json"

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".next", ".nuxt", ".angular", ".svelte-kit",
             "coverage", ".cache", ".vite", ".turbo", "__pycache__", ".venv", "dga"}
SKIP_FILES = {"dga.config.json", "DESIGN_SYSTEM.md", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
              "composer.lock"}
STYLE = {".css", ".scss", ".sass", ".less", ".styl"}
MARKUP = {".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx", ".php", ".twig", ".astro", ".njk", ".hbs", ".erb"}
SCRIPT = {".js", ".mjs", ".cjs", ".ts"}
DATA = {".json"}  # theme.json and similar; package files are skipped below
MAX_BYTES = 1_000_000

NAMED = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
    "yellow": "#ffff00", "orange": "#ffa500", "purple": "#800080", "gray": "#808080", "grey": "#808080",
    "silver": "#c0c0c0", "maroon": "#800000", "navy": "#000080", "teal": "#008080", "olive": "#808000",
    "lime": "#00ff00", "aqua": "#00ffff", "cyan": "#00ffff", "fuchsia": "#ff00ff", "magenta": "#ff00ff",
    "pink": "#ffc0cb", "brown": "#a52a2a", "gold": "#ffd700", "beige": "#f5f5dc", "ivory": "#fffff0",
    "khaki": "#f0e68c", "coral": "#ff7f50", "salmon": "#fa8072", "tomato": "#ff6347", "crimson": "#dc143c",
    "indigo": "#4b0082", "violet": "#ee82ee", "turquoise": "#40e0d0", "tan": "#d2b48c", "lavender": "#e6e6fa",
    "whitesmoke": "#f5f5f5", "gainsboro": "#dcdcdc", "lightgray": "#d3d3d3", "lightgrey": "#d3d3d3",
    "darkgray": "#a9a9a9", "darkgrey": "#a9a9a9", "dimgray": "#696969", "dimgrey": "#696969",
    "darkgreen": "#006400", "darkblue": "#00008b", "darkred": "#8b0000", "steelblue": "#4682b4",
    "royalblue": "#4169e1", "dodgerblue": "#1e90ff", "seagreen": "#2e8b57", "forestgreen": "#228b22",
    "orangered": "#ff4500", "goldenrod": "#daa520", "slategray": "#708090", "slategrey": "#708090",
    "aliceblue": "#f0f8ff", "ghostwhite": "#f8f8ff", "snow": "#fffafa", "linen": "#faf0e6",
}
COLOR_PROPS = r"(?:color|background|background-color|border(?:-(?:top|right|bottom|left|block|inline))?(?:-color)?|outline(?:-color)?|fill|stroke|box-shadow|text-shadow|caret-color|accent-color|text-decoration-color)"
RE_HEX = re.compile(r"(?<![\w&.#/-])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])")
RE_FUNC = re.compile(r"\b(rgba?|hsla?)\(\s*([^)]*?)\s*\)", re.I)
RE_NAMED = re.compile(COLOR_PROPS + r"\s*:\s*([^;{}\"'\n]+)", re.I)
RE_LINK_ATTR = re.compile(r"(?:href|to|xlink:href|src|action|id|for|aria-controls|data-target|data-bs-target)\s*=\s*[\"']?$", re.I)
RE_VAR_DEF = re.compile(r"(?<![\w-])(--[\w-]+)\s*:\s*([^;{}]+);")
RE_FONT_FAMILY = re.compile(r"font-family\s*:\s*([^;{}]+)", re.I)
RE_FONT_SIZE = re.compile(r"font-size\s*:\s*([\d.]+)(px|rem|em|pt)\b", re.I)
RE_FONT_FACE = re.compile(r"@font-face\s*{[^}]*?font-family\s*:\s*['\"]?([^;'\"]+)", re.I | re.S)
RE_GOOGLE = re.compile(r"fonts\.googleapis\.com/css2?\?([^\"'>\s]+)", re.I)
RE_NEXT_FONT = re.compile(r"import\s*{([^}]+)}\s*from\s*['\"]next/font/(google|local)['\"]")
RE_HTML_TAG = re.compile(r"<html\b([^>]*)>", re.I)
RE_ATTR = re.compile(r"\b(lang|dir)\s*=\s*(\{\s*[\"'`]?|[\"'])?([\w-]*)", re.I)
RE_PHYSICAL = re.compile(r"(?<![\w-])(margin-left|margin-right|padding-left|padding-right|border-left|border-right"
                         r"|left|right|text-align\s*:\s*(?:left|right)|float\s*:\s*(?:left|right))\s*:?", re.I)
# React style objects: style={{ marginLeft: 12, textAlign: "left" }}
RE_PHYSICAL_JS = re.compile(r"\b(marginLeft|marginRight|paddingLeft|paddingRight|borderLeft|borderRight"
                            r"|textAlign\s*:\s*[\"']?(?:left|right)|float\s*:\s*[\"'](?:left|right))\s*:?")
# Tailwind utilities with a physical side, and their logical replacement (Tailwind 3.3+).
RE_PHYSICAL_UTIL = re.compile(r"(?<![\w-])-?(ml|mr|pl|pr|left|right|rounded-[lr]|rounded-[tb][lr]|border-[lr]|scroll-m[lr]|scroll-p[lr])-[\w./\[\]#%-]+|(?<![\w-])(text-left|text-right|border-[lr]|float-left|float-right)(?![\w-])")
LOGICAL_UTIL = {"ml": "ms", "mr": "me", "pl": "ps", "pr": "pe", "left": "start", "right": "end", "rounded-l": "rounded-s",
                "rounded-r": "rounded-e", "rounded-tl": "rounded-ss", "rounded-tr": "rounded-se", "rounded-bl": "rounded-es",
                "rounded-br": "rounded-ee", "border-l": "border-s", "border-r": "border-e", "scroll-ml": "scroll-ms",
                "scroll-mr": "scroll-me", "scroll-pl": "scroll-ps", "scroll-pr": "scroll-pe", "text-left": "text-start",
                "text-right": "text-end", "float-left": "float-start", "float-right": "float-end"}
RE_MEDIA = re.compile(r"@media[^{]*?\((min|max)-width\s*:\s*([\d.]+)(px|em|rem)\)", re.I)
# class="…", className="…", className={"…"} or className={`…`}; not className={someVariable}.
RE_CLASS_ATTR = re.compile(r"\b(?:class|className)\s*=\s*(?:\{\s*)?[\"'`]([^\"'`}]+)", re.I)
RE_SELECTOR_BLOCK = re.compile(r"([^{}@;]+)\{", re.S)
RE_IMG = re.compile(r"<img\b[^>]*>", re.I)
COMPONENTS = {
    "button": r"btn|button",
    "card": r"card",
    "navigation": r"nav|navbar|menu|breadcrumb|pagination|tabs?",
    "header": r"header|topbar|masthead",
    "footer": r"footer",
    "form": r"form|input|field|select|textarea|checkbox|radio|switch|label",
    "alert": r"alert|toast|notification|banner|snackbar",
    "tag": r"tag|badge|chip|pill",
    "modal": r"modal|dialog|drawer|popup",
    "table": r"table|grid-row",
    "hero": r"hero|jumbotron|slider|carousel",
}
GLOBAL_ELEMENTS = {"button", "a", "input", "select", "textarea", "h1", "h2", "h3", "h4", "h5", "h6", "p",
                   "ul", "ol", "li", "table", "label", "*", "html", "body", "img", "nav", "header", "footer"}


# --- Color math ---

def hex6(value):
    h = value.lstrip("#").lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return "#" + h[:6], (int(h[6:8], 16) / 255 if len(h) == 8 else 1.0)


def parse_func(name, args):
    parts = [p for p in re.split(r"[\s,/]+", args.strip()) if p]
    if len(parts) < 3 or any(p.startswith("var(") for p in parts):
        return None
    try:
        def num(p, scale):
            return float(p[:-1]) / 100 * scale if p.endswith("%") else float(re.sub(r"deg$", "", p))
        alpha = num(parts[3], 1) if len(parts) > 3 else 1.0
        if name.lower().startswith("rgb"):
            r, g, b = (max(0, min(255, round(num(p, 255)))) for p in parts[:3])
        else:
            h, s, l = num(parts[0], 360) % 360 / 360, num(parts[1], 1), num(parts[2], 1)
            r, g, b = (round(c * 255) for c in colorsys.hls_to_rgb(h, l, s))
    except ValueError:
        return None
    return f"#{r:02x}{g:02x}{b:02x}", round(alpha, 3)


def lab(hex_value):
    rgb = [int(hex_value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    x = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in (x, y, z)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def delta_e(c1, c2):
    """CIEDE2000 between two #rrggbb colors."""
    return delta_e_lab(lab(c1), lab(c2))


def delta_e_lab(lab1, lab2):
    """CIEDE2000 between two CIELAB colors (Sharma, Wu and Dalal, 2005)."""
    (l1, a1, b1), (l2, a2, b2) = lab1, lab2
    c_bar = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(c_bar ** 7 / (c_bar ** 7 + 25 ** 7)))
    a1p, a2p = a1 * (1 + g), a2 * (1 + g)
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = l2 - l1, c2p - c1p
    dh = 0 if c1p * c2p == 0 else (h2p - h1p if abs(h2p - h1p) <= 180 else h2p - h1p - 360 * math.copysign(1, h2p - h1p))
    dhh = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    l_bar, cp_bar = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        h_bar = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        h_bar = (h1p + h2p) / 2
    else:
        h_bar = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(h_bar - 30)) + 0.24 * math.cos(math.radians(2 * h_bar))
         + 0.32 * math.cos(math.radians(3 * h_bar + 6)) - 0.20 * math.cos(math.radians(4 * h_bar - 63)))
    sl = 1 + 0.015 * (l_bar - 50) ** 2 / math.sqrt(20 + (l_bar - 50) ** 2)
    sc, sh = 1 + 0.045 * cp_bar, 1 + 0.015 * cp_bar * t
    rt = (-2 * math.sqrt(cp_bar ** 7 / (cp_bar ** 7 + 25 ** 7))
          * math.sin(math.radians(60 * math.exp(-(((h_bar - 275) / 25) ** 2)))))
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * (dc / sc) * (dhh / sh))


def load_palette():
    """Foundations primitives as {css var: (#rrggbb, alpha)} and, for each primitive, the theme roles
    that point to it in light mode."""
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    prims, roles = {}, defaultdict(list)
    source = tokens["primitives"]

    def value(key, depth=0):
        raw = source[key]["$value"]
        ref = re.fullmatch(r"\{primitives\.([\w-]+)\}", raw)
        return value(ref.group(1), depth + 1) if ref and depth < 10 else raw

    for key, node in source.items():
        if isinstance(node, dict) and node.get("$type") == "color":
            prims[key] = (node["$extensions"]["dga"]["css"], *hex6(value(key)))
    for node in tokens["themes"].values():
        if isinstance(node, dict) and node.get("$type") == "color":
            ext = node["$extensions"]["dga"]
            ref = ext.get("modes", {}).get("light", node["$value"])
            m = re.fullmatch(r"\{primitives\.([\w-]+)\}", str(ref))
            if m:
                roles[m.group(1)].append(ext["css"])
    return prims, roles


def match_color(hex_value, alpha, prims, roles):
    best = None
    for key, (css, phex, palpha) in prims.items():
        d = delta_e(hex_value, phex) + abs(alpha - palpha) * 100
        if best is None or d < best[0]:
            best = (d, key, css, phex)
    d, key, css, phex = best
    kind = "exact" if phex == hex_value and d < 0.5 else ("approximate" if d <= 10 else "none")
    out = {"match": kind, "delta_e": round(d, 1)}
    if kind != "none":
        out.update(token=css, token_value=phex, roles=sorted(roles.get(key, []))[:6])
    else:
        out.update(nearest=css, nearest_value=phex)
    return out


# --- Scanning ---

def source_files(root):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or SKIP_DIRS.intersection(rel.parts[:-1]) or path.name in SKIP_FILES:
            continue
        suffix = path.suffix.lower()
        if suffix in DATA and path.name not in ("theme.json",) and not path.name.startswith("tailwind"):
            continue
        if suffix not in STYLE | MARKUP | SCRIPT | DATA or ".min." in path.name:
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        yield path, rel.as_posix(), suffix


def style_regions(text, suffix):
    """(start, end) spans that hold CSS: the whole file for stylesheets, <style> blocks and style attributes
    for markup, the whole file for scripts and JSON (CSS-in-JS, Tailwind config, theme.json)."""
    if suffix not in MARKUP:
        return [(0, len(text))]
    spans = [m.span(1) for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, re.I | re.S)]
    spans += [m.span(1) for m in re.finditer(r"\bstyle\s*=\s*\"([^\"]*)\"", text, re.I)]
    spans += [m.span(1) for m in re.finditer(r"\bstyle\s*=\s*\{\{(.*?)\}\}", text, re.S)]
    if suffix in {".jsx", ".tsx", ".vue", ".svelte", ".astro"}:
        spans += [m.span(1) for m in re.finditer(r"<script\b[^>]*>(.*?)</script>", text, re.I | re.S)]
        if suffix in {".jsx", ".tsx"}:
            spans = [(0, len(text))]
    return spans


class Scan:
    def __init__(self, root, max_loc):
        self.root, self.max_loc = root, max_loc
        self.colors = defaultdict(lambda: {"count": 0, "forms": set(), "alpha": 1.0, "locations": []})
        self.variables, self.font_families, self.font_faces = [], defaultdict(list), set()
        self.google_fonts, self.next_fonts = set(), set()
        self.font_sizes = defaultdict(list)
        self.html_tags, self.physical = [], defaultdict(list)
        self.physical_utils = defaultdict(list)
        self.breakpoints = defaultdict(int)
        self.classes = defaultdict(lambda: defaultdict(int))
        self.global_selectors, self.important, self.dark_mode = defaultdict(list), [], []
        self.outline_none, self.img_no_alt = [], []
        self.files = 0

    def loc(self, rel, text, pos):
        return f"{rel}:{text.count(chr(10), 0, pos) + 1}"

    def add_list(self, bucket, item):
        if len(bucket) < self.max_loc:
            bucket.append(item)

    def color(self, key_hex, alpha, form, where):
        entry = self.colors[(key_hex, alpha)]
        entry["count"] += 1
        entry["forms"].add(form)
        entry["alpha"] = alpha
        self.add_list(entry["locations"], where)

    def file(self, path, rel, suffix):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            return
        self.files += 1
        for start, end in style_regions(text, suffix):
            self.css(text, start, end, rel, suffix)
        if suffix in MARKUP:
            self.markup(text, rel)
        if suffix == ".ts" and "@Component" in text:
            self.angular_inline(text, rel)
        if suffix in {".jsx", ".tsx"}:
            for m in RE_PHYSICAL_JS.finditer(text):
                prop = re.sub(r"([a-z])([A-Z])", r"\1-\2", re.sub(r"\s*:\s*[\"']?", ": ", m.group(1))).lower()
                self.physical[prop].append(self.loc(rel, text, m.start()))
        for m in RE_GOOGLE.finditer(text):
            for family in re.findall(r"family=([^&]+)", m.group(1).replace("&amp;", "&")):
                self.google_fonts.update(f.split(":")[0].replace("+", " ") for f in family.split("|"))
        for m in RE_NEXT_FONT.finditer(text):
            self.next_fonts.update(f"{n.strip()} ({m.group(2)})" for n in m.group(1).split(",") if n.strip())

    def css(self, text, start, end, rel, suffix):
        # Blank out comments and url(...) with spaces, so positions and line numbers stay the same.
        chunk = re.sub(r"/\*.*?\*/|url\([^)]*\)", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text[start:end], flags=re.S)
        is_style = suffix in STYLE or suffix in MARKUP
        for m in RE_HEX.finditer(chunk):
            before = chunk[max(0, m.start() - 24):m.start()]
            if RE_LINK_ATTR.search(before) or (not is_style and not re.search(r"[\"'`:]\s*$", before)):
                continue
            h, a = hex6(m.group(0))
            self.color(h, round(a, 3), m.group(0).lower(), self.loc(rel, text, start + m.start()))
        for m in RE_FUNC.finditer(chunk):
            parsed = parse_func(m.group(1), m.group(2))
            if parsed:
                self.color(*parsed, m.group(0), self.loc(rel, text, start + m.start()))
        for m in RE_NAMED.finditer(chunk):
            for word in re.findall(r"[a-zA-Z]+", m.group(1)):
                if word.lower() in NAMED:
                    self.color(NAMED[word.lower()], 1.0, word.lower(), self.loc(rel, text, start + m.start()))
        if suffix not in STYLE and suffix not in MARKUP:
            return
        for m in RE_VAR_DEF.finditer(chunk):
            if len(self.variables) < 200:
                self.variables.append({"name": m.group(1), "value": m.group(2).strip()[:80],
                                       "where": self.loc(rel, text, start + m.start())})
        for m in RE_FONT_FAMILY.finditer(chunk):
            value = re.sub(r"\s+", " ", re.sub(r"!important", "", m.group(1))).strip()
            self.add_list(self.font_families[value], self.loc(rel, text, start + m.start()))
        for m in RE_FONT_FACE.finditer(chunk):
            self.font_faces.add(m.group(1).strip())
        for m in RE_FONT_SIZE.finditer(chunk):
            self.font_sizes[(m.group(1).rstrip("0").rstrip(".") if "." in m.group(1) else m.group(1)) + m.group(2).lower()] \
                .append(self.loc(rel, text, start + m.start()))
        for m in RE_PHYSICAL.finditer(chunk):
            prop = re.sub(r"\s+", " ", m.group(1).lower())
            if prop in ("left", "right") and not re.match(r"\s*:", chunk[m.end(1):m.end(1) + 3]):
                continue
            self.physical[prop].append(self.loc(rel, text, start + m.start()))
        for m in RE_MEDIA.finditer(chunk):
            px = float(m.group(2)) * (16 if m.group(3) in ("em", "rem") else 1)
            self.breakpoints[f"{m.group(1)}-width {px:g}px"] += 1
        # In JSX/TSX the whole file is scanned for values; selectors there would be JS member names
        # (.getHeaderGroups, .FormEvent), not CSS. Classes in JSX are counted from className instead.
        selectors = [] if suffix in {".jsx", ".tsx"} else RE_SELECTOR_BLOCK.finditer(chunk)
        for m in selectors:
            at = start + m.start(1) + len(m.group(1)) - len(m.group(1).lstrip())
            for sel in m.group(1).split(","):
                sel = sel.strip()
                if not sel or sel.startswith("--"):
                    continue
                for cls in re.findall(r"\.([a-zA-Z][\w-]*)", sel):
                    self.classes[cls]["selectors"] += 1
                last = re.split(r"[\s>+~]+", sel)[-1]
                element = re.match(r"^([a-z][a-z0-9]*|\*)(?=$|[:\[])", last)
                if element and element.group(1) in GLOBAL_ELEMENTS and "." not in sel and "#" not in sel:
                    self.add_list(self.global_selectors[sel], self.loc(rel, text, at))
                if re.search(r"\.dark\b|\[data-(?:theme|bs-theme|mode)", sel):
                    self.add_list(self.dark_mode, self.loc(rel, text, at))
        for m in re.finditer(r"prefers-color-scheme\s*:\s*dark", chunk):
            self.add_list(self.dark_mode, self.loc(rel, text, start + m.start()))
        for m in re.finditer(r"!important", chunk):
            self.important.append(self.loc(rel, text, start + m.start()))
        for m in re.finditer(r"outline\s*:\s*(?:none|0)\b", chunk):
            self.add_list(self.outline_none, self.loc(rel, text, start + m.start()))

    def angular_inline(self, text, rel):
        """Angular components keep markup in template: `…` and CSS in styles: [`…`] or styles: `…`."""
        def blank_outside(spans):
            keep = [False] * len(text)
            for a, b in spans:
                keep[a:b] = [True] * (b - a)
            return "".join(c if k or c == "\n" else " " for c, k in zip(text, keep))
        templates = [m.span(1) for m in re.finditer(r"\btemplate\s*:\s*`(.*?)`", text, re.S)]
        if templates:
            self.markup(blank_outside(templates), rel)
        styles = [m.span(1) for block in re.finditer(r"\bstyles\s*:\s*(\[.*?\]|`.*?`)", text, re.S)
                  for m in re.finditer(r"`(.*?)`", text[:block.end()]) if m.start() >= block.start()]
        for start, end in styles:
            self.css(text, start, end, rel, ".css")

    def markup(self, text, rel):
        for m in RE_HTML_TAG.finditer(text):
            # A JSX expression that is not a plain string literal (dir={locale === "ar" ? …}) is reported as "dynamic".
            attrs = {k.lower(): ("dynamic" if opener.strip() == "{" else v) for k, opener, v in RE_ATTR.findall(m.group(1))}
            self.html_tags.append({"where": self.loc(rel, text, m.start()), "lang": attrs.get("lang"),
                                   "dir": attrs.get("dir")})
        for m in RE_CLASS_ATTR.finditer(text):
            for u in RE_PHYSICAL_UTIL.finditer(m.group(1)):
                key = u.group(1) or u.group(2)
                self.physical_utils[key].append(self.loc(rel, text, m.start(1) + u.start()))
            for cls in m.group(1).split():
                if re.fullmatch(r"[a-zA-Z][\w:/-]*", cls):
                    self.classes[cls]["markup"] += 1
        for m in RE_IMG.finditer(text):
            if not re.search(r"\balt\s*=", m.group(0), re.I):
                self.add_list(self.img_no_alt, self.loc(rel, text, m.start()))


def size_style(value, text_styles):
    num, unit = re.match(r"([\d.]+)([a-z]+)", value).groups()
    if unit == "em":
        return {"style": None, "note": "relative (em)"}
    px = float(num) * {"px": 1, "rem": 16, "pt": 4 / 3}[unit]
    name, size = min(text_styles.items(), key=lambda kv: abs(kv[1] - px))
    return {"px": round(px, 2), "style": name, "style_px": size,
            "match": "exact" if abs(size - px) < 0.5 else "approximate"}


def report(scan, prims, roles, top):
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    text_styles = {k: float(v["$value"]["fontSize"].rstrip("px")) for k, v in tokens["typography"].items()
                   if isinstance(v.get("$value"), dict) and "fontSize" in v["$value"]}
    colors = []
    for (h, a), e in sorted(scan.colors.items(), key=lambda kv: -kv[1]["count"]):
        colors.append({"value": h if a == 1.0 else f"{h} @ {a:g}", "count": e["count"],
                       "forms": sorted(e["forms"])[:4], **match_color(h, a, prims, roles), "locations": e["locations"]})
    summary = {k: sum(1 for c in colors if c["match"] == k) for k in ("exact", "approximate", "none")}
    components = defaultdict(list)
    for cls, counts in scan.classes.items():
        words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", cls).lower()  # btnNext -> btn-next
        for kind, pattern in COMPONENTS.items():
            if not cls.startswith("dga-") and re.search(rf"(?:^|[-_])(?:{pattern})(?:$|[-_])", words):
                components[kind].append({"class": cls, "markup": counts.get("markup", 0),
                                         "selectors": counts.get("selectors", 0)})
                break
    return {
        "root": str(scan.root),
        "files_scanned": scan.files,
        "colors": {"distinct": len(colors), "uses": sum(c["count"] for c in colors), **summary,
                   "values": colors[:top]},
        "css_variables": {"count": len(scan.variables), "items": scan.variables[:top]},
        "fonts": {"families": [{"value": k, "locations": v} for k, v in scan.font_families.items()],
                  "font_face": sorted(scan.font_faces), "google_fonts": sorted(scan.google_fonts),
                  "next_font": sorted(scan.next_fonts)},
        "font_sizes": [{"value": k, "count": len(v), **size_style(k, text_styles), "locations": v[:scan.max_loc]}
                       for k, v in sorted(scan.font_sizes.items(), key=lambda kv: -len(kv[1]))],
        "direction": {"html": scan.html_tags[:top],
                      "physical_utilities": {k: {"count": len(v), "logical": LOGICAL_UTIL.get(k, k), "locations": v[:scan.max_loc]}
                                             for k, v in sorted(scan.physical_utils.items(), key=lambda kv: -len(kv[1]))},
                      "physical_properties": {k: {"count": len(v), "locations": v[:scan.max_loc]}
                                              for k, v in sorted(scan.physical.items(), key=lambda kv: -len(kv[1]))}},
        "breakpoints": dict(sorted(scan.breakpoints.items(), key=lambda kv: -kv[1])),
        "components": {k: sorted(v, key=lambda c: -(c["markup"] + c["selectors"]))[:15]
                       for k, v in sorted(components.items())},
        "conflicts": {"global_selectors": [{"selector": k, "locations": v} for k, v in scan.global_selectors.items()][:top],
                      "important": {"count": len(scan.important), "locations": scan.important[:scan.max_loc]},
                      "dark_mode": scan.dark_mode},
        "accessibility": {"outline_removed": scan.outline_none, "img_without_alt": scan.img_no_alt},
    }


def scan(root, max_locations=5, top=60):
    """Scan ROOT and return the report dict (what main() prints)."""
    prims, roles = load_palette()
    result = Scan(Path(root), max_locations)
    for path, rel, suffix in source_files(Path(root)):
        result.file(path, rel, suffix)
    return report(result, prims, roles, top)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--max-locations", type=int, default=5, help="locations listed per finding (default 5)")
    ap.add_argument("--top", type=int, default=60, help="items listed per section (default 60)")
    args = ap.parse_args()
    root = Path(args.project).resolve()
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    print(json.dumps(scan(root, args.max_locations, args.top), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
