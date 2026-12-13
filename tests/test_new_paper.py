"""Exercise the real shell entry point in a disposable repository."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class NewPaperTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for name in ("scripts", "templates", "docs"):
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / "papers").mkdir()

    def run_script(self, *args):
        return subprocess.run(["bash", str(self.root / "scripts/new-paper.sh"), *args],
                              cwd="/", text=True, capture_output=True)

    def test_generated_dossier_metadata_and_document_links(self):
        result = self.run_script("Demo-2026")
        self.assertEqual(result.returncode, 0, result.stderr)
        dossier = self.root / "papers/Demo-2026"
        self.assertEqual(len(list(dossier.glob("*.md"))), 4)
        for path in dossier.glob("[ABC]-*.md"):
            text = path.read_text()
            self.assertIn('paper_id: "Demo-2026"', text)
            self.assertNotIn("](../docs/", text)
            self.assertRegex(text, r'created: "\d{4}-\d{2}-\d{2}"')
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if link.startswith("../../docs/"):
                    self.assertTrue((path.parent / link).is_file(), link)
        before = {p.name: p.read_bytes() for p in dossier.iterdir()}
        self.assertNotEqual(self.run_script("Demo-2026").returncode, 0)
        self.assertEqual(before, {p.name: p.read_bytes() for p in dossier.iterdir()})

    def test_chinese_project_name(self):
        result = self.run_script("大论文-变化检测")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "papers/大论文-变化检测/A-解剖.md").read_text()
        self.assertIn('paper_id: "大论文-变化检测"', text)

    def test_rejects_unsafe_or_ambiguous_names_before_writing(self):
        for args in [(), ("../outside",), ("a/b",), ("-option",), ("a b",),
                     (".",), ("demo", "extra")]:
            with self.subTest(args=args):
                self.assertNotEqual(self.run_script(*args).returncode, 0)
        self.assertEqual(list((self.root / "papers").iterdir()), [])

    def test_missing_template_does_not_leave_partial_dossier(self):
        (self.root / "templates/B.md").unlink()
        self.assertNotEqual(self.run_script("Demo").returncode, 0)
        self.assertFalse((self.root / "papers/Demo").exists())


if __name__ == "__main__":
    unittest.main()
