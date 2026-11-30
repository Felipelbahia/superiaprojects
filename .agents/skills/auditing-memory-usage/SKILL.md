---
# Repository: https://github.com/Felipelbahia/superiaprojects
name: auditing-memory-usage
description: Use when the owner asks for a "varredura" (scan) or audit of the Mac's memory, or says the Mac or an app feels heavy, slow or memory-hungry, swap or compressed memory is high after hours of IDE use, orphan processes from Antigravity, Gemini, Claude, Kilo or codex pile up, memory keeps growing, or asks to check a project's code for memory leaks or unnecessary memory use.
author: Super IA Projects / Felipe Bahia
license: MIT
---
# Auditing Memory Usage

## Overview
Two phases, in order: **Phase 0** the machine (processes that pile up), **Phase 1** the project's **code** (memory that grows and never returns). Every finding has evidence and a fix. Nothing is killed or fixed without the owner's ok. Never `purge` or RAM cleaners: they backfire.

## Phase 0: the machine
Run `python3 .agents/scripts/check_memoria.py` (read-only). Not in this project: run the kit's copy, path in `.agents/SIPS-CONSUMIDOS.md`.

### Standing authorization: a plain "varredura" request
When the owner asks for a scan, audit or "check the memory" **without restricting anything**, run `check_memoria.py --varredura` and do not ask first. It already:
- quits **OneDrive, Google Drive, Dropbox, Telegram and Slack** (like ⌘Q, never SIGKILL; an app that does not leave is only reported);
- ends **orphans** (agy, stopped "Plugin" hosts, MCP/claude/kilo/codex with no parent) with `SIGTERM`, no prompt; `SIGKILL` for survivors still needs an ok;
- prints **programs and processes by full name with consumption** (see "Report format").
Anything else needs the owner's ok, named one by one: Chrome, WhatsApp, Docker/OrbStack, Playwright browsers, and **any Antigravity window or conversation**. If the owner restricts the request ("só olhe", "não feche o Slack"), obey it and do not use `--varredura`.

### Report format (the owner wants full names and numbers)
Never abbreviate a name. `top` cuts the command at 16 characters ("Google Chrome He"): take the name from the `.app` folder or the process path (the script does). Always show:
1. **Programs open**: full app name, process count, memory including compressed, and how much of it is already compressed.
2. **Heavy processes outside apps**: PID, full name, size, age.
3. **Antigravity windows**: `window N | project (full folder, e.g. Plinq/Martech/PLQ - Videos Confy) | extension host PID | processes | memory | last activity`. Read from `~/Library/Application Support/Antigravity IDE/logs/<latest>/window*/` (the script does). Say that the window UI ("renderer" processes) is not counted: it is a child of the main process, not of the host.
4. Before/after of swap, compressor, load and node, so the owner sees what the scan gained.

### Steps
1. Read the traffic light and "Como resolver". Show the owner the findings, never raw `ps`.
2. Orphans or stopped hosts: under `--varredura` they are ended already; otherwise offer `--limpar` (lists targets, asks ok, `SIGTERM`; `SIGKILL` only for survivors, after a second ok). Then re-run the check: children of what was ended can become orphans.
3. No orphans, memory still high: the weight is in open windows. Name the oldest, emptiest window (full project name, host memory, last activity) and ask before closing it. A window whose host is gone costs 0 and needs no action.
4. Before closing a window, confirm which project it is: a window can be **reopened by another number** (the host of window 4 died and the same project came back as window 5). A window named "not identified" may be an active project: say so and ask, never guess.
5. Docker/OrbStack: the script only advises; ask before touching containers.
6. Chrome is the usual heavy item (49 processes, ~5 GB compressed after hours). It can take 10 s to quit; wait and check before saying it is closed.

Run it after closing Antigravity windows or conversations and at the end of long sessions. In the Claude terminal, leave with `/exit`.

Hard rules: never kill the session's own terminal, host or `claude`; never print `ps` `command` or `comm` (title-rewritten processes carry tokens), `mcp_config.json` or `.claude.json`. Criteria and macOS traps: `references/ambiente-macos.md`.

## Phase 1: the code
1. Detect languages; read only the matching section of `references/checklists.md`.
2. Run its greps on source dirs only (skip `node_modules`, `.git`, `.venv`, generated files).
3. Confirm each hit by reading the code: a finding only if the resource is never released or has no bound.
4. Rank: runs forever (servers, watchers, loops) > per-request growth > one-off scripts.
5. Report one row per finding: `# | file:line | What grows | Why it is a leak | How to fix`.
6. Ask which fixes to apply, apply only those, re-run the greps.

## Rules
- No evidence (path + line), no finding. Nothing found: "no findings" plus the greps run.
- Short-lived scripts that exit are low severity.
- Leak not visible in code: measure before and after (heap snapshot for JS, `tracemalloc` for Python, `leaks <pid>` on macOS, AddressSanitizer for C/C++).

## Common mistakes
- Flagging every `setInterval` or global list: check for `clear`/bound first.
- Killing a process because it is `ppid=1`: an active hub also is; check its clients.
- Reading `ps -o rss` as real use: it misses what went to the compressor.
- Reporting "PLQ" when the folder is "PLQ - Videos Confy": a path regex that stops at the first space cuts the name. Use the full folder.
- Closing an unidentified window because it "looks idle": check the window list first (`osascript` System Events) and the project it came back as.
- Trusting a host PID that no longer exists: a dead host means 0 MB, not "heavy".
