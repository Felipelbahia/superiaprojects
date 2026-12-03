#!/usr/bin/env python3
"""check_inbox.py - inbox notes follow the protocol (docs/protocolo-inbox.md in the kit hub).

Usage:
    python3 check_inbox.py [PROJECT]      # default: current folder

Looks at PROJECT/inbox/*.md and inbox/arquivo/*.md (never README.md). Checks, per note:
  - the name starts with a known prefix (GERAL-, CONTINUAR-, MELHORIA-, FUNCTION-, EXECINIT- or none) and NNN (3 digits);
  - the number is not repeated inside the same prefix (archive counts);
  - the header has Status, Aberto em, Pedido por and Origem, and Status is at most 120 characters;
  - the sections the note type requires exist (table in docs/modelo-nota-inbox.md).
Notes opened before 2026-12-03 are exempt (a note with no date counts as new only if the file changed since then).
Exit 0: nothing found. Exit 1: every finding, one per line; it is a warning, never a gate (the owner decided it only warns).
Standard library only.
"""

import re
import sys
from datetime import date, datetime
from pathlib import Path

CUTOFF = date(2026, 12, 3)
STATUS_MAX = 120
NAME = re.compile(r"^(?:(GERAL|CONTINUAR|MELHORIA|FUNCTION|EXECINIT)-)?(\d{3})-")
DATE = re.compile(r"Aberto em:?\s*(\d{4}-\d{2}-\d{2})")
HEADER_FIELDS = (
    ("Status", re.compile(r"^Status:", re.MULTILINE)),
    ("Aberto em", re.compile(r"Aberto em:")),
    ("Pedido por", re.compile(r"Pedido por:")),
    ("Origem", re.compile(r"(?:Projeto de origem|Origem):", re.IGNORECASE)),
)
REQUIRED = {
    "NNN": ["Resumo", "Contexto", "O quê", "Por quê", "Para quê", "Como", "Onde", "Critérios de aceite"],
    "GERAL": ["Resumo", "O quê", "Como", "Efeitos e impactos"],
    "CONTINUAR": ["Resumo", "Contexto", "O quê", "Como", "Onde", "Dependências", "Critérios de aceite", "Prompt de retomada"],
    "MELHORIA": ["Resumo", "Contexto", "O quê", "Por quê", "Para quê", "Como", "Onde", "Critérios de aceite", "Prompt de retomada"],
    "FUNCTION": ["Resumo", "Contexto", "O quê", "Por quê", "Para quê", "Especificação", "Referências", "Casos e exemplos",
                 "Conflitos e decisões em aberto", "Restrições", "Como", "Onde", "Dependências", "Critérios de aceite",
                 "Prompt de retomada"],
    "EXECINIT": ["Resumo", "Contexto", "Como", "Critérios de aceite", "Prompt de retomada"],
}


def is_new(path: Path, text: str) -> bool:
    found = DATE.search(text)
    if found:
        return date.fromisoformat(found.group(1)) >= CUTOFF
    return datetime.fromtimestamp(path.stat().st_mtime).date() >= CUTOFF


def notes(project: Path) -> list[Path]:
    found = []
    for folder in (project / "inbox", project / "inbox" / "arquivo"):
        if folder.is_dir():
            found += sorted(p for p in folder.glob("*.md") if p.name != "README.md")
    return found


def check(project: Path) -> list[str]:
    findings: list[str] = []
    groups: dict[tuple[str, str], list[bool]] = {}
    for path in notes(project):
        text = path.read_text(encoding="utf-8", errors="replace")
        new = is_new(path, text)
        match = NAME.match(path.name)
        if match:
            groups.setdefault((match.group(1) or "NNN", match.group(2)), []).append(new)
        if not new:
            continue
        label = f"{path.parent.name}/{path.name}"
        if not match:
            findings.append(f"{label}: prefixo ou número inválido (use GERAL-, CONTINUAR-, MELHORIA-, FUNCTION-, EXECINIT- ou NNN-)")
            continue
        kind = match.group(1) or "NNN"
        head = "\n".join(text.splitlines()[:12])
        for field, pattern in HEADER_FIELDS:
            if not pattern.search(head):
                findings.append(f"{label}: cabeçalho sem {field}")
        status = re.search(r"^Status:\s*([^·\n]*)", head, re.MULTILINE)
        if status and len(status.group(1).strip()) > STATUS_MAX:
            findings.append(f"{label}: Status com {len(status.group(1).strip())} caracteres (máximo {STATUS_MAX}; histórico vai no corpo)")
        titles = [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]
        for section in REQUIRED[kind]:
            if not any(t.startswith(section) for t in titles):
                findings.append(f"{label}: falta a seção '{section}' ({kind})")
    for (kind, number), flags in sorted(groups.items()):
        if len(flags) > 1 and any(flags):
            name = number if kind == "NNN" else f"{kind}-{number}"
            findings.append(f"contador repetido: {name} aparece {len(flags)} vezes (conta arquivo/)")
    return findings


def main() -> int:
    project = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    findings = check(project)
    for line in findings:
        print(line)
    if not findings:
        print("inbox ok")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
