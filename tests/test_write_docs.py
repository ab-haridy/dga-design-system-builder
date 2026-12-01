"""Tests for scripts/write_docs.py. Run: python3 -m unittest discover tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "write_docs.py"
REPO = "https://github.com/ab-haridy/dga-design-system-builder"


def run(project, *extra):
    cmd = [sys.executable, str(SCRIPT), str(project), "--stack", "html", "--dga-path", "assets/dga", "--date", "2026-11-30", *extra]
    return json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)


class WriteDocs(unittest.TestCase):
    def test_new_project_files_name_repo_and_fill_everything(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            self.assertEqual([f["action"] for f in run(p, "--mode", "new")["files"]], ["add", "add"])
            self.assertFalse((p / "DESIGN_SYSTEM.md").exists(), "dry run writes nothing")
            run(p, "--mode", "new", "--component", "button", "--file", "index.html", "--apply")
            doc = (p / "DESIGN_SYSTEM.md").read_text(encoding="utf-8")
            self.assertIn(REPO, doc)
            self.assertNotIn("{{", doc)
            self.assertIn("`assets/dga/fonts/`", doc)
            config = json.loads((p / "dga.config.json").read_text(encoding="utf-8"))
            self.assertEqual((config["source"], config["stack"], config["mode"]), (REPO, "html", "new"))
            self.assertNotIn("{{", json.dumps(config))

    def test_rerun_keeps_install_date_and_phases(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            run(p, "--mode", "existing", "--phase", "foundation", "--apply")
            subprocess.run([sys.executable, str(SCRIPT), str(p), "--stack", "html", "--dga-path", "assets/dga", "--mode", "existing",
                            "--phase", "components", "--date", "2026-12-15", "--apply"], check=True, capture_output=True)
            config = json.loads((p / "dga.config.json").read_text(encoding="utf-8"))
            self.assertEqual((config["installedAt"], config["updatedAt"]), ("2026-11-30", "2026-12-15"))
            self.assertEqual(config["phasesApplied"], ["foundation", "components"])


if __name__ == "__main__":
    unittest.main()
