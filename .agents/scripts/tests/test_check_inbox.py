"""Tests for check_inbox.py (inbox note names, counters, header and sections by type).

Run from the 0 Padrões root: python3 -m unittest discover -s .agents/scripts/tests
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_inbox", SCRIPTS / "check_inbox.py")
assert _spec is not None and _spec.loader is not None
ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci)

SECTIONS = {
    "MELHORIA": ["Resumo", "Contexto", "O quê", "Por quê", "Para quê", "Como", "Onde", "Critérios de aceite", "Prompt de retomada"],
    "CONTINUAR": ["Resumo", "Contexto", "O quê", "Como", "Onde", "Dependências", "Critérios de aceite", "Prompt de retomada"],
}


def note(kind: str, date: str = "2026-12-04", status: str = "na inbox", drop: str = "") -> str:
    head = f"# {kind}-001 — t\nStatus: {status} · Aberto em: {date} · Pedido por: dono · Origem: proj\n\n"
    body = "".join(f"## {s}\ntexto\n\n" for s in SECTIONS[kind] if s != drop)
    return head + body


class CheckInbox(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "inbox" / "arquivo").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name: str, text: str, archived: bool = False) -> None:
        folder = self.root / "inbox" / ("arquivo" if archived else "")
        (folder / name).write_text(text, encoding="utf-8")

    def run_check(self) -> list[str]:
        return ci.check(self.root)

    def test_valid_notes_pass(self):
        self.put("MELHORIA-001-ajuste.md", note("MELHORIA"))
        self.put("CONTINUAR-001-retomar.md", note("CONTINUAR"))
        self.assertEqual(self.run_check(), [])

    def test_old_note_is_exempt(self):
        self.put("P012-velho.md", "# P012\nStatus: x · Aberto em: 2026-11-19\n")
        self.assertEqual(self.run_check(), [])

    def test_unknown_prefix_is_flagged(self):
        self.put("P013-novo.md", note("MELHORIA"))
        self.assertTrue(any("prefixo" in f and "P013-novo.md" in f for f in self.run_check()))

    def test_continuar_atualizar_is_flagged(self):
        self.put("CONTINUAR-ATUALIZAR-001-x.md", note("MELHORIA"))
        self.assertTrue(any("prefixo" in f for f in self.run_check()))

    def test_duplicate_counter_per_prefix_counts_archive(self):
        self.put("MELHORIA-001-a.md", note("MELHORIA"))
        self.put("MELHORIA-001-b.md", note("MELHORIA"), archived=True)
        self.assertTrue(any("contador" in f and "MELHORIA-001" in f for f in self.run_check()))

    def test_same_number_other_prefix_is_fine(self):
        self.put("MELHORIA-001-a.md", note("MELHORIA"))
        self.put("CONTINUAR-001-a.md", note("CONTINUAR"))
        self.assertEqual(self.run_check(), [])

    def test_missing_section_is_flagged(self):
        self.put("MELHORIA-001-a.md", note("MELHORIA", drop="Critérios de aceite"))
        self.assertTrue(any("Critérios de aceite" in f for f in self.run_check()))

    def test_long_status_is_flagged(self):
        self.put("MELHORIA-001-a.md", note("MELHORIA", status="x" * 130))
        self.assertTrue(any("Status" in f for f in self.run_check()))

    def test_missing_header_field_is_flagged(self):
        text = note("MELHORIA").replace(" · Pedido por: dono", "")
        self.put("MELHORIA-001-a.md", text)
        self.assertTrue(any("Pedido por" in f for f in self.run_check()))

    def test_no_inbox_is_ok(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(ci.check(Path(empty)), [])

    def test_readme_and_non_md_ignored(self):
        self.put("README.md", "qualquer")
        self.put("007-x.json", "{}")
        self.assertEqual(self.run_check(), [])


if __name__ == "__main__":
    unittest.main()
