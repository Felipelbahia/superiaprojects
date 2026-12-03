"""Tests for propagar_protocolo_inbox.py (one project at a time: rules rebuilt, inbox README block)."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("propagar_protocolo_inbox", SCRIPTS / "propagar_protocolo_inbox.py")
assert _spec is not None and _spec.loader is not None
pp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pp)

OLD_README = "# Inbox\n\n## Como contribuir\n1. algo do projeto\n\n## Nota de retomada: `CONTINUAR-NNN-Titulo.md`\ntexto antigo\n\n## Revisão\nregra do projeto\n"


class Propagar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.proj = Path(self.tmp.name) / "proj"
        (self.proj / "inbox").mkdir(parents=True)
        (self.proj / "inbox" / "README.md").write_text(OLD_README, encoding="utf-8")
        self.readme = self.proj / "inbox" / "README.md"

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_changes_nothing(self):
        self.assertIn("dry run", pp.update_readme(self.proj, False))
        self.assertEqual(self.readme.read_text(encoding="utf-8"), OLD_README)

    def test_apply_replaces_old_section_and_keeps_project_text(self):
        pp.update_readme(self.proj, True)
        text = self.readme.read_text(encoding="utf-8")
        self.assertIn(pp.MARK, text)
        self.assertIn("algo do projeto", text)
        self.assertIn("regra do projeto", text)
        self.assertNotIn("texto antigo", text)

    def test_apply_twice_is_idempotent(self):
        pp.update_readme(self.proj, True)
        first = self.readme.read_text(encoding="utf-8")
        self.assertEqual(pp.update_readme(self.proj, True), "readme: already up to date")
        self.assertEqual(self.readme.read_text(encoding="utf-8"), first)
        self.assertEqual(first.count(pp.MARK), 2)

    def test_missing_readme_is_created(self):
        self.readme.unlink()
        pp.update_readme(self.proj, True)
        self.assertIn(pp.MARK, self.readme.read_text(encoding="utf-8"))

    def test_no_inbox_folder_is_skipped(self):
        self.readme.unlink()
        (self.proj / "inbox").rmdir()
        self.assertIn("skipped", pp.update_readme(self.proj, True))
        self.assertFalse((self.proj / "inbox").exists())

    def test_unreadable_rules_block_and_touch_nothing(self):
        (self.proj / "CLAUDE.md").write_text("sem titulo\n", encoding="utf-8")
        self.assertEqual(pp.main([str(self.proj), "--apply", "--backup-dir", str(Path(self.tmp.name) / "bk")]), 3)
        self.assertEqual(self.readme.read_text(encoding="utf-8"), OLD_README)

    def test_no_claude_md_still_updates_readme(self):
        self.assertEqual(pp.main([str(self.proj), "--apply", "--backup-dir", str(Path(self.tmp.name) / "bk")]), 0)
        self.assertIn(pp.MARK, self.readme.read_text(encoding="utf-8"))

    def test_parse_rules_uses_the_last_modules_line(self):
        text = "# CLAUDE.md - Meu Projeto\n- Modules: <core, ...>\n## Project\n- Modules: core, code\n"
        self.assertEqual(pp.parse_rules(text), ("Meu Projeto", "core,code"))
        self.assertIsNone(pp.parse_rules("sem titulo"))
        self.assertEqual(pp.parse_rules("# AGENTS.md - OpenReplay\n- Modules: core, code\n"), ("OpenReplay", "core,code"))


if __name__ == "__main__":
    unittest.main()
