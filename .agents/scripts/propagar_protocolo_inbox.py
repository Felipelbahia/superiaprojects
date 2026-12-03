#!/usr/bin/env python3
"""propagar_protocolo_inbox.py - bring the kit's inbox protocol to ONE project (never a batch).

Usage:
    python3 propagar_protocolo_inbox.py PROJECT [--apply] [--backup-dir DIR]

Default is a dry run (prints what would change). With --apply, for the project:
  1. back up CLAUDE.md, AGENTS.md, .cursorrules and .claude/CLAUDE.md (to --backup-dir);
  2. rebuild CLAUDE.md with assemble_rules.py from the project's own `- Modules:` line and title, then sync_rules.py;
  3. prove nothing of the owner's was lost with check_local_rules.py. Old text accepted as adapted: only a `- **Label**` line whose label the new kit text still has (the kit rewrote it);
     any other missing line restores the backups (exit 3);
  4. in inbox/README.md (when the project has an inbox/ folder) replace the old CONTINUAR/EXECINIT/FUNCTION convention
     sections with one block that points to the hub (marker `<!-- protocolo-inbox -->`), or create a minimal README.
Never commits, never touches other files. Idempotent. Standard library only.
Exit 0 ok / nothing to do, 2 usage error, 3 blocked (backups restored).
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent.parent
SCRIPTS = KIT / ".agents" / "scripts"
MARK = "<!-- protocolo-inbox -->"
RULE_FILES = ("CLAUDE.md", "AGENTS.md", ".cursorrules", ".claude/CLAUDE.md")
OLD_SECTIONS = ("## Nota de retomada", "## Primeira execução adiada", "## Trabalho a continuar", "## Função futura")
BLOCK = f"""{MARK}
## Tipos de nota e prefixos

Regra única do kit, nunca copiada aqui: `{KIT}/docs/protocolo-inbox.md` (qual prefixo usar, nome, contador, origem no nome, isenção) e o modelo de nota `{KIT}/docs/modelo-nota-inbox.md`. Resumo: `NNN-assunto`, `GERAL-NNN` (aviso do kit), `CONTINUAR-NNN-Titulo` (sessão parou com trabalho inacabado), `MELHORIA-NNN-Titulo` (melhoria rápida, cabe numa sessão), `FUNCTION-NNN-Titulo` (implementação nova a fazer), `EXECINIT-NNN-Titulo` (pronto e testado, falta a primeira execução). Cada prefixo tem contador próprio, contando `arquivo/`; nenhum outro prefixo. Nota que vem de outro projeto leva a origem no nome (`NNN-<origem>-assunto.md`). Quem cria a nota não começa o trabalho nem commita sem pedido. Check: `python3 {SCRIPTS}/check_inbox.py .` (só avisa; notas abertas antes de 2026-12-03 são isentas).
{MARK}
"""
MINIMAL_README = "# Inbox\n\nItens adiados deste projeto (não analisados até o dono pedir; concluídos vão para `arquivo/`, nunca apagados).\n\n" + BLOCK


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def squash(text: str) -> str:
    """Letters and digits only: check_local_rules prints lines without symbols such as backticks."""
    return re.sub(r"\W+", "", text)


def parse_rules(text: str) -> tuple[str, str] | None:
    first = text.splitlines()[0] if text else ""
    title = re.match(r"# (?:CLAUDE|AGENTS)\.md - (.+)$", first)
    modules = re.findall(r"^- Modules:\s*(.+)$", text, re.MULTILINE)
    if not title or not modules:
        return None
    return title.group(1).strip(), modules[-1].replace(" ", "")


def readme_text(old: str) -> str:
    if MARK in old:
        a = old.index(MARK)
        b = old.index(MARK, a + len(MARK)) + len(MARK)
        return old[:a] + BLOCK + old[b:].lstrip("\n")
    parts = re.split(r"(?m)^(?=## )", old)
    kept = [p for p in parts if not p.startswith(OLD_SECTIONS)]
    text = "".join(kept).rstrip("\n") + "\n\n"
    return text + BLOCK


def update_readme(project: Path, apply: bool) -> str:
    inbox = project / "inbox"
    if not inbox.is_dir():
        return "readme: no inbox/ folder, skipped"
    readme = inbox / "README.md"
    new = MINIMAL_README if not readme.exists() else readme_text(readme.read_text(encoding="utf-8"))
    if readme.exists() and readme.read_text(encoding="utf-8") == new:
        return "readme: already up to date"
    if apply:
        readme.write_text(new, encoding="utf-8")
    return f"readme: {'created' if not readme.exists() else 'updated'}{'' if apply else ' (dry run)'}"


def restore(project: Path, backup: Path) -> None:
    for name in RULE_FILES:
        saved = backup / name.replace("/", "__")
        target = project / name
        if saved.exists():
            shutil.copy2(saved, target)
    run([sys.executable, str(SCRIPTS / "sync_rules.py")], project)


def update_rules(project: Path, backup: Path, apply: bool) -> tuple[int, str]:
    claude = project / "CLAUDE.md"
    if not claude.exists():
        return 0, "rules: no CLAUDE.md, skipped"
    parsed = parse_rules(claude.read_text(encoding="utf-8"))
    if parsed is None:
        return 3, "rules: BLOCKED, cannot read title or `- Modules:` from CLAUDE.md"
    title, modules = parsed
    if not apply:
        return 0, f"rules: would rebuild with modules {modules} and title {title!r} (dry run)"
    backup.mkdir(parents=True, exist_ok=True)
    for name in RULE_FILES:
        if (project / name).exists():
            shutil.copy2(project / name, backup / name.replace("/", "__"))
    before = backup / "CLAUDE.md"
    for step in (
        [sys.executable, str(SCRIPTS / "assemble_rules.py"), "--modules", modules, "--title", title],
        [sys.executable, str(SCRIPTS / "sync_rules.py")],
    ):
        done = run(step, project)
        if done.returncode != 0:
            restore(project, backup)
            return 3, f"rules: BLOCKED at {Path(step[1]).name} (exit {done.returncode}), backups restored: {done.stdout[-300:]}{done.stderr[-300:]}"
    check = run([sys.executable, str(SCRIPTS / "check_local_rules.py"), str(before), str(claude)], project)
    adapted_lines: list[str] = []
    if check.returncode != 0:
        missing = [line.strip(" -") for line in check.stdout.splitlines() if line.startswith("  - ")]
        new_text_now = claude.read_text(encoding="utf-8")
        for old_line in before.read_text(encoding="utf-8").splitlines():
            label = re.match(r"- \*\*[^*]+\*\*", old_line)
            if label and label.group(0) in new_text_now and any(squash(old_line).startswith(squash(m)[:40]) for m in missing):
                adapted_lines.append(old_line)
        if adapted_lines:
            adapted = backup / "adaptadas.md"
            adapted.write_text("\n".join(adapted_lines) + "\n", encoding="utf-8")
            check = run([sys.executable, str(SCRIPTS / "check_local_rules.py"), str(before), str(claude), "--adapted", str(adapted)], project)
        if check.returncode != 0:
            restore(project, backup)
            return 3, f"rules: BLOCKED, owner rule would be lost, backups restored:\n{check.stdout[-800:]}"
    new_text = claude.read_text(encoding="utf-8")
    diff = len([1 for a, b in zip(before.read_text(encoding="utf-8").splitlines(), new_text.splitlines()) if a != b])
    ok = "docs/protocolo-inbox.md" in new_text
    parity = run([sys.executable, str(SCRIPTS / "sync_rules.py"), "--check"], project)
    return (0 if ok and parity.returncode == 0 else 3), f"rules: rebuilt ({modules}); check_local_rules ok ({len(adapted_lines)} old kit line(s) adapted: {[x[:50] for x in adapted_lines]}); ~{diff} changed lines; protocol bullet {'present' if ok else 'MISSING'}; {parity.stdout.strip().splitlines()[-1] if parity.stdout.strip() else 'no parity output'}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--backup-dir")
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"not a folder: {project}")
        return 2
    backup = Path(args.backup_dir) if args.backup_dir else Path("/private/tmp") / f"protocolo-inbox-{project.name.replace(' ', '_')}"
    code, rules_line = update_rules(project, backup, args.apply)
    print(rules_line)
    if code == 0:
        print(update_readme(project, args.apply))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
