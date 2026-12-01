#!/usr/bin/env python3
"""Detect the stack of a project folder, read-only.

Prints JSON:
  stack         "nextjs" | "angular" | "vue" | "wordpress" | "drupal" | "html" | null
  candidates    every stack with evidence; more than one means "ask the user"
  ambiguous     true when candidates has more than one stack
  version       the framework version range found, when there is one
  variant       extra detail: wordpress "block" | "classic", vue "nuxt", nextjs "app" | "pages"
  project       "new" (no source yet) | "existing"
  installed     contents of dga.config.json when the skill ran here before, else null
  tailwind      {"version": "3" | "4" | "unknown", "evidence": [...]} or null
  css_frameworks other CSS libraries found (bootstrap, bulma, foundation, materialize, mui, vuetify, angular-material)
  evidence      why each candidate was chosen
  root          the folder that was checked (a WordPress theme or Drupal theme folder when one was found)

Usage: python3 scripts/detect_stack.py [PATH]   (default: current folder)
Never writes to the project.
"""
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", "vendor", "dist", "build", ".next", ".nuxt", ".angular", "coverage", ".cache"}
NOT_SOURCE = {"readme", "readme.md", "license", "license.md", "license.txt", ".gitignore", ".gitattributes",
              ".editorconfig", ".ds_store", "changelog.md", ".nvmrc", "dga.config.json"}
CSS_FRAMEWORKS = {
    "bootstrap": "bootstrap", "bulma": "bulma", "foundation-sites": "foundation", "materialize-css": "materialize",
    "@mui/material": "mui", "vuetify": "vuetify", "@angular/material": "angular-material", "primevue": "primevue",
    "primeng": "primeng", "antd": "antd", "element-plus": "element-plus",
}


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def files(root, pattern, limit=400):
    """Glob below root, skipping dependency and build folders."""
    out = []
    for p in root.rglob(pattern):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        out.append(p)
        if len(out) >= limit:
            break
    return out


def major(spec):
    m = re.search(r"(\d+)", spec or "")
    return m.group(1) if m else "unknown"


def detect(root):
    root = root.resolve()
    evidence, candidates = {}, []
    version, variant = {}, {}

    def add(stack, why, ver=None, var=None):
        if stack not in candidates:
            candidates.append(stack)
        evidence.setdefault(stack, []).append(why)
        if ver and stack not in version:
            version[stack] = ver
        if var and stack not in variant:
            variant[stack] = var

    pkg = read_json(root / "package.json") or {}
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

    # --- JavaScript frameworks ---
    if "next" in deps:
        # The app router needs a root layout; an app/ folder that only holds CSS (common with shadcn) is not one.
        app_dir = any((root / d / f"layout.{e}").exists() for d in ("app", "src/app") for e in ("tsx", "jsx", "ts", "js"))
        add("nextjs", f"package.json: next {deps['next']}", deps["next"], "app" if app_dir else "pages")
    if "@angular/core" in deps:
        add("angular", f"package.json: @angular/core {deps['@angular/core']}", deps["@angular/core"])
    elif (root / "angular.json").exists():
        add("angular", "angular.json")
    if "nuxt" in deps:
        add("vue", f"package.json: nuxt {deps['nuxt']}", deps.get("vue") or deps["nuxt"], "nuxt")
    elif "vue" in deps:
        add("vue", f"package.json: vue {deps['vue']}", deps["vue"])

    # --- WordPress: a site (wp-config.php / wp-content) or a theme folder ---
    theme_root = None
    style = root / "style.css"
    if style.exists() and re.search(r"^\s*\*?\s*Theme Name:", style.read_text(encoding="utf-8", errors="ignore")[:2000], re.M):
        theme_root = root
    elif (root / "wp-config.php").exists() or (root / "wp-content").is_dir():
        add("wordpress", "wp-config.php or wp-content/")
        for s in files(root / "wp-content" / "themes", "style.css", 50) if (root / "wp-content" / "themes").is_dir() else []:
            if "Theme Name:" in s.read_text(encoding="utf-8", errors="ignore")[:2000]:
                theme_root = s.parent
                break
    if theme_root:
        block = (theme_root / "theme.json").exists() and ((theme_root / "templates").is_dir() or (theme_root / "parts").is_dir())
        add("wordpress", f"theme style.css header in {theme_root.relative_to(root) if theme_root != root else '.'}",
            var="block" if block else "classic")

    # --- Drupal: composer, core folder, or a theme/module .info.yml ---
    composer = read_json(root / "composer.json") or {}
    creq = {**composer.get("require", {}), **composer.get("require-dev", {})}
    for name in ("drupal/core", "drupal/core-recommended", "drupal/recommended-project"):
        if name in creq:
            add("drupal", f"composer.json: {name} {creq[name]}", creq[name])
            break
    if (root / "web" / "core").is_dir() or (root / "core" / "lib" / "Drupal.php").exists():
        add("drupal", "Drupal core folder")
    for info in files(root, "*.info.yml", 50):
        text = info.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"^core_version_requirement:", text, re.M):
            kind = re.search(r"^type:\s*(\w+)", text, re.M)
            req = re.search(r"^core_version_requirement:\s*(.+)$", text, re.M).group(1).strip().strip("'\"")
            add("drupal", f"{info.relative_to(root)} ({kind.group(1) if kind else 'extension'})", req)
            break

    # --- Plain HTML: HTML pages and no framework found ---
    if not candidates:
        pages = [p for p in files(root, "*.html", 50) if "node_modules" not in p.parts]
        if pages:
            add("html", f"{len(pages)} .html file(s), e.g. {pages[0].relative_to(root)}")
        elif pkg:
            add("html", "package.json without a known framework (static or Vite project)")

    # --- New or existing ---
    source = [p for p in root.iterdir() if p.name.lower() not in NOT_SOURCE and not p.name.startswith(".")] if root.is_dir() else []
    project = "existing" if source else "new"

    # --- Tailwind ---
    tw_evidence, tw_version = [], None
    if "tailwindcss" in deps:
        tw_version = major(deps["tailwindcss"])
        tw_evidence.append(f"package.json: tailwindcss {deps['tailwindcss']}")
    if "@tailwindcss/postcss" in deps or "@tailwindcss/vite" in deps:
        tw_version = "4"
        tw_evidence.append("@tailwindcss/postcss or @tailwindcss/vite")
    configs = [p.name for p in root.glob("tailwind.config.*")]
    if configs:
        tw_evidence.append(", ".join(configs))
        tw_version = tw_version or "3"
    for css in files(root, "*.css", 200):
        if re.search(r'@import\s+["\']tailwindcss["\']', css.read_text(encoding="utf-8", errors="ignore")):
            tw_evidence.append(f'@import "tailwindcss" in {css.relative_to(root)}')
            tw_version = "4"
            break
    tailwind = {"version": tw_version or "unknown", "evidence": tw_evidence} if tw_evidence else None

    frameworks = sorted({label for dep, label in CSS_FRAMEWORKS.items() if dep in deps})
    if not frameworks:
        for page in files(root, "*.html", 30) + files(root, "*.php", 30) + files(root, "*.twig", 30):
            if re.search(r"bootstrap(\.min)?\.css", page.read_text(encoding="utf-8", errors="ignore")):
                frameworks = ["bootstrap"]
                break

    stack = candidates[0] if len(candidates) == 1 else None
    return {
        "stack": stack,
        "candidates": candidates,
        "ambiguous": len(candidates) > 1,
        "version": version.get(stack) if stack else version or None,
        "variant": variant.get(stack) if stack else variant or None,
        "project": project,
        "installed": read_json(root / "dga.config.json"),
        "tailwind": tailwind,
        "css_frameworks": frameworks,
        "evidence": evidence,
        "root": str(theme_root or root),
    }


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    print(json.dumps(detect(root), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
