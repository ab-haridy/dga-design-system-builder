#!/usr/bin/env python3
"""Draft the change report for an existing project, read-only.

Runs the same read-only steps the skill runs before asking for approval (detect_stack, scan_project,
the attribution and copy_assets dry runs) and fills references/report-template.md with what they found:
files, color mapping, fonts and sizes, components, conflicts, RTL breakers, accessibility, phases.
Lines marked «راجع» need a person's judgment (the skill reviews them before showing the report).

Usage: python3 scripts/report.py PROJECT [--stack STACK] [--date YYYY-MM-DD]
Prints Markdown (Arabic). Never writes to the project.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attribution  # noqa: E402
import copy_assets  # noqa: E402
import detect_stack  # noqa: E402
import scan_project  # noqa: E402

# Where the layer goes and which file links it, per stack (from references/adapters/*.md).
WIRING = {
    "html": ("assets/dga", "كل صفحة HTML (أو القالب المشترك)", "رابط dga.css في <head> قبل CSS المشروع", True),
    "nextjs": ("public/dga", "app/layout.tsx أو app/globals.css", "استيراد dga.css قبل CSS المشروع", True),
    "angular": ("public/dga", "angular.json (styles)", "dga.css أول عنصر في styles", False),
    "vue": ("src/assets/dga", "src/main.(ts|js)", "استيراد dga.css قبل CSS المشروع", False),
    "wordpress": ("assets/dga", "functions.php", "wp_enqueue_style لـ dga.css قبل CSS الثيم", True),
    "drupal": ("assets/dga", "*.libraries.yml و*.info.yml", "مكتبة dga في libraries الثيم", True),
}
# Project class keywords -> the dga component that replaces them.
COMPONENT_MAP = {
    "button": ("dga-btn (dga-btn--primary / --secondary-outline / --neutral …)", "إعادة تنسيق (فئات)"),
    "card": ("dga-card + dga-card__body / __title / __description", "إعادة تنسيق، وقد تتغير البنية"),
    "navigation": ("dga-header + dga-header__nav / __item (dga-header.js لقائمة الجوال)", "تعديل البنية (HTML)"),
    "alert": ("dga-alert dga-alert--info / --success / --warning / --error", "إعادة تنسيق، وتعديل البنية"),
    "form": ("dga-field + dga-label + dga-input + dga-input__field", "إعادة تنسيق، وتعديل البنية"),
    "breadcrumb": ("dga-breadcrumb", "تعديل البنية"),
    "pagination": ("dga-pagination", "تعديل البنية"),
    "tag": ("dga-tag", "إعادة تنسيق (فئات)"),
    "footer": ("dga-footer", "تعديل البنية"),
    "header": ("dga-header + dga-header__nav / __item", "تعديل البنية"),
    "hero": ("قسم بأصناف المشروع يقرأ رموز dga (لا مكون hero في النظام)", "إعادة تنسيق بالرموز"),
    "modal": ("<dialog> أو مكون المشروع، بألوان dga وزواياه (لا مكون dialog في النظام بعد)", "إعادة تنسيق بالرموز"),
}
VARIANTS = {
    "alert": [("warning", "dga-alert dga-alert--warning"), ("danger", "dga-alert dga-alert--error"), ("error", "dga-alert dga-alert--error"),
              ("success", "dga-alert dga-alert--success"), ("info", "dga-alert dga-alert--info")],
    "button": [("secondary", "dga-btn dga-btn--secondary-outline"), ("outline", "dga-btn dga-btn--secondary-outline"),
               ("danger", "dga-btn dga-btn--destructive"), ("link", "dga-btn dga-btn--transparent"),
               ("light", "dga-btn dga-btn--neutral"), ("primary", "dga-btn (الأساسي هو الافتراضي)")],
}


def component_target(group, cls, default, stack):
    """The dga class for one project class: the variant its name says, and the header wiring for the stack."""
    for word, target in VARIANTS.get(group, []):
        if word in cls.lower():
            return target
    if group == "navigation" and stack in ("angular", "vue", "nextjs"):
        how = {"angular": "قائمة الجوال signal داخل المكوّن", "vue": "قائمة الجوال ref داخل المكوّن",
               "nextjs": "dga-header.js عبر <Script>"}[stack]
        return f"dga-header + dga-header__nav / __item ({how})"
    return default


TOP_COLORS = 15
MATCH = {"exact": "تام", "approximate": "تقريبي", "none": "لا مقابل"}


def table(head, rows):
    if not rows:
        return "لا شيء.\n"
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def where(locations, limit=3):
    shown = ", ".join(f"`{loc}`" for loc in locations[:limit])
    return shown + (f" و{len(locations) - limit} غيرها" if len(locations) > limit else "")


def build(root, stack=None, date=None):
    date = date or datetime.date.today().isoformat()
    info = detect_stack.detect(root)
    stack = stack or info["stack"]
    if stack not in WIRING:
        raise SystemExit(f"stack not known: {stack!r}. Pass --stack.")
    scan = scan_project.scan(root, 3)
    dest, link_file, link_how, with_js = WIRING[stack]
    if stack == "nextjs":
        router = info.get("variant") or "app"
        app_file = next((f"{d}/{n}.{e}" for d in ("pages", "src/pages") for n in ("_app",) for e in ("tsx", "jsx", "js")
                         if (root / d / f"{n}.{e}").exists()), "pages/_app.tsx")
        link_file = "app/layout.tsx" if router == "app" else app_file
    tw_version = (info.get("tailwind") or {}).get("version") if isinstance(info.get("tailwind"), dict) else info.get("tailwind")
    assets = copy_assets.plan(root, dest, with_demo=False, with_tailwind=tw_version == "4", with_js=with_js)
    attrib = attribution.plan(root, stack, date, None)
    colors = scan["colors"]
    direction = scan["direction"]
    tw = tw_version or "لا"
    shadcn = None
    if (root / "components.json").exists():
        try:
            shadcn = json.loads((root / "components.json").read_text(encoding="utf-8"))
        except ValueError:
            shadcn = {}
    frameworks = ", ".join(info.get("css_frameworks") or []) or "لا"
    name = root.name

    md = [f"# تقرير تطبيق نظام التصميم الحكومي (كود المنصات) — {name}\n",
          f"التاريخ: {date} · التقنية: {stack} {info.get('version') or ''}{' (' + info['variant'] + ')' if info.get('variant') else ''}"
          f" · Tailwind: {tw} · مكتبات CSS: {frameworks}",
          "حالة البناء قبل أي تعديل: «راجع: شغّل البناء واكتب النتيجة»\n"]

    # Summary
    rtl_count = sum(v["count"] for v in direction["physical_properties"].values())
    langs = sorted({(h.get("lang") or "—", h.get("dir") or "—") for h in direction["html"]})
    comp_count = sum(len(v) for v in scan["components"].values())
    md += ["## الملخص\n",
           f"- إضافة طبقة كود المنصات (`{dest}/css/dga.css` والخطوط) وربطها في {link_file}.",
           f"- الألوان المكتوبة مباشرة: {colors['distinct']} (الاستعمالات: {colors['uses']}). تام: {colors['exact']}، تقريبي: {colors['approximate']}، بلا مقابل: {colors['none']}.",
           f"- فئات المكونات: {comp_count}، في {len(scan['components'])} مجموعات، تُستبدل بمكونات النظام.",
           f"- الاتجاه الحالي (`lang`/`dir`): {'يُضبط حسب لغة الصفحة (ديناميكي)' if any('dynamic' in pair for pair in langs) else (', '.join(f'{a}/{b}' for a, b in langs) or 'غير محدد')}. الخصائص الفيزيائية التي تكسر RTL: {rtl_count}" + (f"، والأصناف الفيزيائية في الوسوم: {sum(v['count'] for v in direction.get('physical_utilities', {}).values())}." if direction.get("physical_utilities") else "."),
           *([f"- المشروع يستعمل shadcn/ui: ألوان مكوناته من `{(shadcn.get('tailwind') or {}).get('config', 'tailwind.config.js')}` عبر `hsl(var(--primary))` وأمثالها. ربط هذه الألوان برموز dga يغيّر كل مكونات shadcn دفعة واحدة، وهو أكبر أثر بأقل تعديل."] if shadcn is not None else []),
           "- كل التعديلات على مراحل، ويُشغَّل البناء بعد كل مرحلة.\n"]

    # Files
    rows = [[a["file"], "إضافة" if a["action"] == "add" else ("بلا تغيير" if a["action"] == "unchanged" else "استبدال"),
             "طبقة كود المنصات، وفي أعلاها تنبيه يذكر مستودع المهارة" if a["file"].endswith("dga.css") else "طبقة كود المنصات" if a["file"].endswith(".css") else ("خطوط IBM Plex" if "/fonts/" in a["file"] else "قائمة الجوال")]
            for a in assets if not a["file"].endswith(".woff2") or "Arabic-Regular" in a["file"]]
    fonts_count = sum(1 for a in assets if a["file"].endswith(".woff2"))
    rows = [r if not r[0].endswith(".woff2") else [f"{dest}/fonts/ ({fonts_count} ملفات woff2 وOFL.txt)", r[1], r[2]] for r in rows if not r[0].endswith("OFL.txt")]
    rows.append([link_file, "تعديل", link_how])
    demo_dest = {"vue": "public/dga"}.get(stack, dest)
    rows.append([f"{demo_dest}/dga-demo.html", "إضافة (اختياري)", "صفحة عرض كل المكونات، للتحقق فقط"])
    for a in attrib:
        if a["action"] == "manual":
            reason = ("التوثيق يدوي: الثيم بلا templates/html.html.twig، يُنسخ من core/modules/system/templates/ أولًا"
                      if "html.html.twig" in a["file"] else f"التوثيق يدوي: {a.get('reason', '')}")
        elif stack == "nextjs":
            reason = "التوثيق (إلزامي): generator في metadata ويذكر مستودع المهارة (React لا يُخرج تعليقات HTML)"
        else:
            reason = "التوثيق (إلزامي) في <head>: تعليق + meta generator يذكران مستودع المهارة"
        rows.append([a["file"], {"insert": "تعديل", "update": "تعديل", "unchanged": "بلا تغيير", "manual": "يدوي"}[a["action"]], reason])
    if any(h.get("lang") not in ("ar", "dynamic") or h.get("dir") not in ("rtl", "dynamic") for h in direction["html"]):
        rows += [[h["where"].rsplit(":", 1)[0], "تعديل", 'lang="ar" dir="rtl"'] for h in direction["html"]]
    if shadcn is not None:
        cfg = (shadcn.get("tailwind") or {}).get("config", "tailwind.config.js")
        css = (shadcn.get("tailwind") or {}).get("css")
        rows.append([cfg, "تعديل", "ألوان shadcn (`primary` و`secondary` و`muted` و`accent` و`destructive` و`border` و`input` و`ring` …) وزواياها تقرأ `var(--dga-…)` مباشرة بدل `hsl(var(--…))`"])
        if css:
            rows.append([css, "تعديل", "حذف متغيرات shadcn (`--primary` …) بعد نقلها إلى الإعداد، أو إبقاؤها لمكونات خارج Tailwind «راجع»"])
    rows += [["DESIGN_SYSTEM.md", "إضافة", "دليل المطورين، ويذكر مستودع المهارة (إلزامي)"],
             ["dga.config.json", "إضافة", "سجل التثبيت للترقية لاحقًا، وفيه مستودع المهارة في source (إلزامي)"]]
    merged = {}
    for f, action, reason in rows:
        if f in merged:
            merged[f][2] += "، و" + reason
        else:
            merged[f] = [f, action, reason]
    md += ["## الملفات\n", table(["الملف", "إضافة / تعديل", "السبب"], list(merged.values()))]

    # Colors
    rows = []
    for c in colors["values"]:
        match = MATCH[c["match"]] + (f" (ΔE {c['delta_e']})" if c["match"] == "approximate" else "")
        if c["match"] == "none" or not c.get("token"):
            target = "— «راجع: يُستبدل أو يبقى»"
        else:
            # The primitive, plus the semantic tokens that use it: pick the one that fits the property (text, background, border).
            roles = c.get("roles") or []
            target = f"`{c['token']}`" + (f" — مثل {', '.join(f'`{r}`' for r in roles[:3])}" if roles else "")
        rows.append([f"`{c['value']}`", f"{c['count']} ({where(c['locations'], 2)})", target, match])
    head = ["اللون الحالي", "مواضع الاستعمال", "الرمز المقابل", "التطابق"]
    appendix = []
    if len(rows) > TOP_COLORS:
        shown = table(head, rows[:TOP_COLORS]) + f"\nهذه أكثر {TOP_COLORS} لونًا استعمالًا من {colors['distinct']}. الجدول الكامل في الملحق آخر التقرير" + (f" (أكثر {len(rows)} لونًا)" if len(rows) < colors["distinct"] else "") + ".\n"
        appendix = ["## ملحق: كل الألوان المكتوبة مباشرة\n", table(head, rows)]
    else:
        shown = table(head, rows)
    md += ["## تحويل الألوان\n", shown]

    # Fonts and sizes
    rows = [[f"`{f['value']}`", "IBM Plex Sans Arabic (`--dga-font-family-text`)", where(f["locations"])] for f in scan["fonts"]["families"]]
    rows += [[f"Google Fonts: {g}", "يُحذف: الخط مضمّن في المشروع", "—"] for g in scan["fonts"]["google_fonts"]]
    rows += [[f"font-size: {s['value']}", f"{s['style']} ({s['style_px']:g}px)" if s.get("style") else "«راجع»", where(s["locations"])] for s in scan["font_sizes"]]
    md += ["## الخطوط وأحجام النص\n", table(["الحالي", "المقابل", "المواضع"], rows)]

    # Components
    rows = []
    for group, items in sorted(scan["components"].items()):
        target, kind = COMPONENT_MAP.get(group, ("«راجع»", "«راجع»"))
        for it in items:
            unused = it["markup"] == 0
            rows.append([f"`.{it['class']}` ({it['markup']} في الوسوم)", component_target(group, it["class"], target, stack),
                         "غير مستعمل في الوسوم: تُحذف قاعدته «راجع: قد يستعمله محتوى من قاعدة البيانات»" if unused else kind])
    md += ["## المكونات\n", table(["المكون الحالي", "مكون النظام", "النوع"], rows)]

    # Conflicts
    conf = scan["conflicts"]
    lines = []
    if info.get("css_frameworks"):
        lines.append(f"- مكتبات CSS: {frameworks}. تعيد تنسيق العناصر نفسها، فتُحمَّل dga.css بعدها أو تُزال المكتبة في مرحلة لاحقة «راجع».")
    for g in conf["global_selectors"]:
        lines.append(f"- محدد عام `{g['selector']}` في {where(g['locations'])}: يغيّر عناصر المكونات. يُنقل إلى فئة أو يُحذف إن كان يكرر ما في dga.css.")
    if conf["important"]["count"]:
        lines.append(f"- `!important` {conf['important']['count']} مرة: قد يغلب قواعد dga.")
    if conf["dark_mode"]:
        lines.append(f"- وضع داكن موجود ({where(conf['dark_mode'])}): يُدمج مع وضع dga الداكن أو يُعطَّل «راجع».")
    if shadcn is not None:
        lines.append("- shadcn/ui: متغيراته أرقام HSL تُغلَّف بـ `hsl()`، ورموز dga ألوان كاملة، فلا تُوضع رموز dga داخل `--primary`. يُعدَّل الإعداد ليقرأ `var(--dga-…)` مباشرة. انظر `references/adapters/nextjs.md` قسم shadcn/ui.")
    if tw_version:
        lines.append(f"- Tailwind {tw_version}: " + ("تُربط الرموز عبر dga-tailwind.css." if tw_version == "4" else "تُربط ألوان `tailwind.config` وزواياه بـ `var(--dga-…)`."))
    md += ["## التعارضات\n", "\n".join(lines) + "\n" if lines else "لا شيء.\n"]

    # RTL and accessibility
    lines = [f"- `{prop}` {v['count']} مرة ({where(v['locations'])}): تُستبدل بالخاصية المنطقية." for prop, v in direction["physical_properties"].items()]
    utils = direction.get("physical_utilities") or {}
    if utils:
        total = sum(v["count"] for v in utils.values())
        pairs = "، ".join(f"`{k}` → `{v['logical']}` ({v['count']})" for k, v in list(utils.items())[:8])
        lines.append(f"- أصناف Tailwind فيزيائية في الوسوم: {total}. تُستبدل بالمنطقية: {pairs}.")
    acc = scan["accessibility"]
    if acc["outline_removed"]:
        lines.append(f"- إلغاء إطار التركيز في {where(acc['outline_removed'])}: يُحذف، فإطار dga يظهر.")
    if acc["img_without_alt"]:
        lines.append(f"- صور بلا `alt` في {where(acc['img_without_alt'])}: يُضاف نص بديل، أو `alt=\"\"` للزخرفية «راجع».")
    md += ["## الاتجاه وإتاحة الوصول\n", "\n".join(lines) + "\n" if lines else "لا شيء.\n"]

    md += ["## المخاطر\n",
           "- تغيّر الألوان التقريبية والخط يغيّر شكل الصفحات كلها. يُتحقق بلقطات قبل وبعد بعرض 1280 و390.",
           "- قلب الاتجاه إلى RTL يعكس ترتيب العناصر. يُتحقق من الصفحات الرئيسية بعد المرحلة الأولى.",
           "- «راجع: أي سلوك JS يعتمد على أسماء الفئات القديمة»\n",
           "## المراحل المقترحة\n",
           f"1. الأساس: نسخ الطبقة والخطوط، وربطها في {link_file}، " + ("" if any('dynamic' in pair for pair in langs) else "و`lang`/`dir`، ") + f"والتوثيق (إلزامي): ذكر مستودع المهارة في head و`DESIGN_SYSTEM.md` و`dga.config.json` وأعلى `dga.css`.",
           "2. الألوان والخطوط: استبدال القيم المكتوبة مباشرة بالرموز حسب الجدول، وحذف رابط Google Fonts.",
           "3. المكونات: الأزرار والروابط والحقول ثم البطاقات والتنبيهات ثم الترويسة والتذييل.",
           "4. الاتجاه وإتاحة الوصول: الخصائص المنطقية، وإطار التركيز، والنص البديل.",
           "بعد كل مرحلة: تشغيل البناء، ولقطات بعرض 1280 و390 في الوضعين.\n",
           "## ما لن يتغير\n",
           "المحتوى والنصوص، والروابط والمسارات، ومنطق التطبيق والخادم، والملفات خارج ما في جدول الملفات.\n",
           "## الموافقة\n",
           "هل أبدأ؟\n- كل المراحل\n- مراحل محددة: <أرقام>\n- لا\n"]
    md += appendix
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--stack", choices=sorted(WIRING))
    ap.add_argument("--date")
    args = ap.parse_args()
    print(build(Path(args.project).resolve(), args.stack, args.date))


if __name__ == "__main__":
    main()
