"""Templates, demo pages and adapters must not use bracket or arbitrary-value classes."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("assets/templates", "assets/demo", "references")
SUFFIXES = {".html", ".tsx", ".ts", ".vue", ".css", ".md"}
CLASS_ATTR = re.compile(r"""class(?:Name)?=(?:"([^"]*)"|'([^']*)'|\{`([^`]*)`\})""")
ARBITRARY = re.compile(r"\[|\]|-\((?:--|length:)")
SHORTHAND = re.compile(r"\b[a-z]+(?:-[a-z]+)*-(?:\[[^\]\s]+\]|\((?:length:)?--[\w-]+\))")


class NoArbitraryClasses(unittest.TestCase):
    def files(self):
        for folder in FOLDERS:
            yield from (p for p in (ROOT / folder).rglob("*") if p.suffix in SUFFIXES)

    def test_class_attributes(self):
        found = []
        for path in self.files():
            for match in CLASS_ATTR.finditer(path.read_text(encoding="utf-8")):
                value = re.sub(r"\$\{[^}]*\}", "", next(g for g in match.groups() if g is not None))
                if ARBITRARY.search(value):
                    found.append(f"{path.relative_to(ROOT)}: {value}")
        self.assertEqual(found, [])

    def test_utility_shorthand_in_text(self):
        found = [f"{p.relative_to(ROOT)}: {m}" for p in self.files() for m in SHORTHAND.findall(p.read_text(encoding="utf-8"))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
