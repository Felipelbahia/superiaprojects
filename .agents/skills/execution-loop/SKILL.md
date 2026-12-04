---
# Repository: https://github.com/Felipelbahia/superiaprojects-marketing
# Status: Customizada / Modificada localmente por Felipe Bahia
name: execution-loop
description: Use when starting a non-trivial new feature, build, refactor, or significant change that needs a documented, quality-gated development cycle — also called "Loop de Execução" — before writing implementation code.
author: Futuro Mercado / Felipe Bahia (@felipelbahia) & Felipe Bahia (Futuro Mercado)
license: MIT
metadata:
  author: Futuro Mercado / Felipe Bahia (@felipelbahia) & Felipe Bahia (Futuro Mercado)
  version: 1.0.0
---
# Execution Loop
*(a.k.a. "Loop de Execução")*

## Overview

Take an order, dig until it is understood and confirmed by the owner, specify, plan, execute, and prove the result meets what was **asked and confirmed**: Brainstorm → Espec → Plan → Execução → QA (0-10 per item) → Debug only if an item is below 10 (a `sugestão` goes to the inbox, never reopens the loop). Every phase writes a numbered markdown file to a per-run folder, so the cycle is auditable. Each phase uses the skill that fits it (table below) and the loop spends tokens only where a fresh context or a model call adds something a script cannot.

## When to Use

- A new feature, build, refactor, or "significant change" (CLAUDE.md's Request Classifier: COMPLEX CODE / DESIGN-UI / New Feature-Build).
- Any task that benefits from an explicit, gradeable definition of "done" instead of an implicit one.
- **NOT** for one-line fixes, pure Q&A, or SIMPLE TASK requests (run/check/list/known-issue debug) — the overhead isn't worth it.
- CLAUDE.md's Global Socratic Gate decides *when* to offer this skill to the user; this skill defines *how* the loop runs once accepted.

## Core Pattern

```
Orchestrate (this skill; dispatch workflow `/orchestrate` only if Execução needs
             several specialists in parallel)
 └─ 00 Brainstorm  → skill: brainstorming              (once — clarify the ask)
 └─ 01 Espec       → skill: spec-writing + rubric here  ⎫  (rubric reviewed by a
                                                        ⎪   fresh subagent before approval)
 └─ 02 Plan        → skill: plan-writing                ⎬  cycle 1
 └─ 03 Execução    → skill: executing-plans             ⎪
 └─ 04 QA          → fresh reviewer subagent            ⎭  (independent-review.md)
     any item < 10?
        └─ 05 Debug → fresh investigator + skill: systematic-debugging
        └─ 06 Espec → correction table only (Delta), then Execução and QA
     all items = 10  → loop ends; every `sugestão` goes to `inbox/MELHORIA-`
     Orçamento (default 2 cycles) spent, still < 10 → STOP, hand the decision to the owner
```

**Reaching sub-skills, agents, workflows:** skills live at `.agents/skills/<name>/SKILL.md`, agents at `.agents/agents/<name>.md`, workflows (`/command`) at `.agents/workflows/<name>.md`. Not in this project? They are in the global base (`/Users/macbookpro/Documents/IA Projects/_Plataforma/0 Padrões/.agents/`): resolve with `python3 "/Users/macbookpro/Documents/IA Projects/_Plataforma/0 Padrões/.agents/scripts/resolve_skill.py" <name>`. `brainstorming`, `spec-writing`, `plan-writing`, `executing-plans` and `systematic-debugging` are in the SIP núcleo (already linked in recent projects); `opus-haiku` and `project-defines` are not. An `Unknown skill` is not an error: resolve it the same way and tell the owner in one line. An agent is *who* works; a workflow is a procedure run with `/name`.

## Quick Reference

**Folder & file convention**

| Level | Path | Rule |
|---|---|---|
| Root | `.agents/plans/execution-loops/` (inside the project's `.agents/plans/`, next to its audits and artifact exports; plural name so it never collides with this skill's own folder in `.agents/skills/execution-loop/`) | One per project, created once. **Legacy:** a project that still has `execution-loops/` at its root keeps using it (one history per project) until the owner asks to migrate it (`mv` into `.agents/plans/`, fix the links). |
| Date | `.../AAAA_MM_DD/` | Date the loop **started**. Reuse the existing folder when resuming a loop already in progress — a new day does not mean a new folder. Only a genuinely new demand gets today's date folder. |
| Goal | `.../<Título Curto do Objetivo>/` | Short, human-readable title (same style as CLAUDE.md's `{Task Name}` convention — not a slug). |
| Phase file | `.../NN Nome.md` | Two-digit counter, **never resets** for the life of the run — it keeps climbing across every cycle and restart. |

Phase names, in order: `Brainstorm` → `Espec` → `Plan` → `Execução` → `QA` → `Debug`.

**Phase contents**

| Phase | Produces | Sub-skill / agent |
|---|---|---|
| Brainstorm | Clarified objective, scope, out-of-scope, answered questions, and the **Orçamento**. Ends with `Requisitos confirmados`: the order as numbered requirements R1..Rn **in the owner's words**, the understanding echoed back with one example of the expected result, and the owner's explicit confirmation. Nothing is specified before that. Also list every step that downloads and runs third-party code or changes the agent's own configuration (settings, permissions, hooks) and agree how each runs: the owner runs it with `! <command>`, or approves a narrow exact-command permission rule that the loop removes at the end (a chat go-ahead does not lift the permission classifier). List every irreversible operation too (migration, production data, deletion, sending to people or external services), each with a backup or a way back and the owner's OK. | **REQUIRED SUB-SKILL:** brainstorming |
| Espec | Problem/Solution/Decisões plus the numbered QA rubric (template below), no scores. Every R of the Brainstorm is cited by at least one item (every R covered, no item without an R). Also: check the project's and the global `.agents/skills/` for a domain skill the objective needs and name it for Plan/Execução; for a new capability, check the ARCHITECTURE capabilities table and run `oss-scout` before the Espec if absent; for a technology, read the `## Stack` block and lockfile and consult Context7 for the **installed** version. For `Tipo: código` with something runnable (app, CLI, workflow), one item is a real run of the Brainstorm example (the project's run command; `webapp-testing` for a browser flow), never only the suite. | **REQUIRED SUB-SKILL:** spec-writing (the rubric is this skill's addition) |
| Plan | Step-by-step plan that satisfies every rubric item | **REQUIRED SUB-SKILL:** plan-writing |
| Execução | Log of what was actually done — commands run, files touched, diffs — the evidence trail QA checks against. Gate for every code item, before QA: review the whole `git diff`, then run the lint and the **full** test suite (never only the "affected" suites) with the code frozen; both must be green (except tests already failing in the baseline of the Opening, reported by name). An edit made while the suite runs voids that run. For documents and data the gate is `verify.py` (skill `deliverable-verification`). **QA is dispatched only after the mechanical gate is green**: a fresh reviewer is never spent on code a script already rejects. No commit during the loop: the Execução log records the diff, and the commit happens at Close, only with the owner's OK (project rules). | **REQUIRED SUB-SKILL:** executing-plans (nest workflow `/tdd-cycle` inside this phase for code-heavy items that need strict red-green-refactor) |
| QA | Re-grades the SAME rubric from the latest Espec (see template below). A score is earned by verifiable evidence — a command output, a diff, a passing test — never by self-assessment. | Run skill `code-review-checklist` as a baseline quality gate under every code-shaped item. Dispatch agent `code-reviewer` for a deeper security/performance pass on non-trivial code, and agent `qa-automation-engineer` when an item's evidence requires an E2E/browser flow. None of these replace the rubric grading — they're evidence sources for it. The whole QA runs in a fresh reviewer subagent (see "Context per phase" and "Who grades"). |
| Debug | Only when an item scores < 10: root-cause hypothesis → investigation → fix decision that feeds the next Espec. Run by a fresh investigator subagent (`independent-review.md`). | **REQUIRED SUB-SKILL:** systematic-debugging (and/or workflow `/debug`) |

## Context per phase

Whoever evaluates or improves works in a **fresh subagent that never saw the conversation**, so the main session stays small and the grade is not shaped by what the author meant. Every loop, every item, session model (never below `sonnet`); contract: `independent-review.md`.

| Phase | Who runs it | Receives | Returns |
|---|---|---|---|
| Brainstorm | main session | the owner's dialogue | `NN Brainstorm.md` |
| Espec | main session | `Requisitos confirmados`; declares `Tipo:` | `NN Espec.md` (rubric, Decisões) |
| Revisão da rubrica | fresh subagent | `Requisitos confirmados` + Espec | verdict per item + uncovered requirements; the main session revises it, then the owner approves; the result is recorded in the Espec |
| Plan | main session | Espec | `NN Plan.md` |
| Execução | main session; writing delegated per `opus-haiku` | Plan | `NN Execução.md` (claims, never evidence) |
| QA | fresh subagent | *Inputs* of `independent-review.md` (incl. diff and Execução log) | `NN QA.md`: grades + findings (classe, severidade); short reply |
| Debug | fresh subagent, when an item is < 10 | `Requisitos confirmados`, failing rows and `bloqueia` findings, what was done for them (*Debug scope*) | `NN Debug.md`: root causes and what the next rubric must demand |
| Espec do ciclo 2 | main session | `NN Debug.md` + `NN QA.md`, not memory | `NN Espec.md`: correction table, **Delta** (below); also the plan |

## Implementation

**Espec rubric template:**
```markdown
Tipo: <código | conteúdo | dados | automação | skill/regras>
| # | Req | Item | Critério de aceite | Evidência |
|---|-----|------|---------------------|-----------|
| 1 | R1  | ...  | ...                 | command or test to run + the files to read (beyond the diff and the log, the QA reads nothing else) |
```

**QA grading template (same items, now scored):**
```markdown
| # | Nota (0-10) | Evidência |
|---|-------------|-----------|
| 1 | ...         | ...       |
```

**Grading rule (non-negotiable):**
- 10/10 = fully met with cited proof. Anything below 10 means "not done yet" — no partial credit for "almost."
- One item below 10 is enough to restart the whole cycle from Espec.
- Never grade Execução from memory — re-derive evidence the same way (`grep`, `diff`, run the actual test/command), exactly as skill `verification-before-completion` requires project-wide.
- A test count cited as evidence comes from a full-suite run made after the last edit of that item; a partial or stale run earns no score.

**Opening (before the Execução of cycle 1):** record in the Plan the sha base (`git rev-parse HEAD`), the `Scope:`, a snapshot of `git status --porcelain` (whole repo) and the baseline of the full suite: test count and failing tests by name. **No baseline recorded:** the QA rebuilds it by running the suite in a `git worktree` of the sha base before grading. The diff of the loop, the only definition: `git diff --name-status <sha base>` plus the untracked files, over the whole repo; a new path outside the `Scope:` that is not in the snapshot is a finding. From cycle 2 on, the same list is compared with the one in the previous QA (this catches deleted files). A failing test that is not in the baseline belongs to this loop.

**Data deliverables (scraped or API data):** the item is "new stratified sample of ≥ 30 rows with divergence ≤ X%", X agreed in the Brainstorm, never "0 contradictions"; record the rate per round; a waived measurement is "não medido", never 10. Procedure and prompt: skill `conferencia-por-amostra`; run the hub `checklist.py` at every code cycle.

**Who grades:** the author never grades own work. Every item is graded by the fresh QA reviewer of `independent-review.md` (session model, never below `sonnet`), who also reports findings beyond the rubric. *Mechanical items* are graded by a script or test re-run every cycle (skill `deliverable-verification`, never written from scratch), and the reviewer quotes its output. *Fidelity items* are graded from the reviewer's claim table (≥ 8 claims per document, absences included; any CONTRADICTED claim fails the item; no table = not graded). A CONTRADICTED claim a script can check becomes a new check, so the same error never needs a reviewer again.

**Delta (cycle 2 onward):** the new Espec exists only to fix what the QA failed. It is one table, `| Item | Causa | Correção | Teste que prova |`, one row per failing item: the cause cites the section of `NN Debug.md` (path, not a copy), the correction says what changes, the test is the command that turns the item to 10. It never restates the problem, the requirements or the passing items (they stay "unchanged since `NN QA.md`, grade 10"); a decision enters only when a correction needs it. The table is the plan: no separate Plan file in these cycles. The next QA re-runs every automated check (full suite, `verify.py`, the tests written in earlier cycles) and grades the failing items plus any item whose files appear in the cycle's diff; the other items are not re-graded and keep their grade, unless one of their checks turns red: that is a regression, the item loses its 10 and the finding is `bloqueia`. For fidelity items it re-checks only the changed sections plus every claim flagged before. Items graded by reading have no check, so a regression there is caught only when their files are in the diff: a known limit.

**Orçamento:** the Brainstorm declares it, default **2 cycles**. When it is spent and an item is still below 10, STOP and ask the owner: extend, accept a 9 on a non-blocking item (never on security, data or a regression; recorded in `NN Aceite.md` as `aceito pelo dono`, never a 10), or narrow the scope.

**Safety valve:** whatever the budget, after 5 full cycles with any item below 10, STOP. Do not open a 6th Espec automatically. Write `NN Aceite.md` naming the remaining gaps, then present them to the user and ask how to proceed (narrow scope, accept a lower bar, bring in a different specialist skill, etc.).

**Close (every item at 10):** run the Brainstorm example for real and show the owner the result (output, screen or file); the owner's acceptance in the chat is recorded in `NN Aceite.md` (never in a QA file), and without it the loop is not closed. Then, only with the owner's OK, commit by path the files of the `Scope:`. The `sugestão` findings go into one `inbox/MELHORIA-NNN` note (never analyzed here).

**Resuming vs. starting fresh:** before creating anything, check whether this continues a loop already in progress (the user references it, or an incomplete goal-folder already exists for this exact objective). If so, reuse its date+goal folder and keep the file counter climbing — do not create a new date folder. Only a genuinely new demand gets a fresh date folder.

**Reopening after close:** a loop that ended at 10/10 certifies only the rubric it graded. When new sources, deliverables or demands for the same objective arrive, do not let the old grade cover them. Open a new Espec in the same goal folder (the file counter keeps climbing, never resets) whose rubric items name the new material, and list in the Execução file what was delivered after the last QA and is not yet graded. The 5-cycle safety valve counts per Espec rubric: a reopened rubric starts its own count.

## Execução Model Rule (Haiku delegation)

**REQUIRED SUB-SKILL:** `opus-haiku` is the single source of this rule (it applies to Execução only). By default the main session keeps Brainstorm, Espec, Plan and the orchestration, and delegates the *writing* of each Plan item to subagents on the cheapest model (`model: "haiku"` on every call). QA, Debug and the rubric review go to fresh subagents ("Context per phase").

Loop-specific points (details, retry cap and skip conditions live in the skill):
- The briefing copies the Espec rubric items and the user's requirements **verbatim**; before leaving Execução, compare the subagent reports against the full rubric list.
- QA is never done by the writer. Debug: a fresh investigator (session model) diagnoses, a cheap subagent applies the fix.
- The Execução log records which items went to which subagent/model.
- Skip the delegation when the user says "sem Haiku" / "faça direto", or per the skill's "Do NOT delegate" list.

**Reader subagents (they read images or documents and return findings):** session model, never below `sonnet`. Use the template and the final cross-check in `reader-briefing.md`; the cross-check is done by the main session, never by a reader.

## Docs Gate (only when the project has `_projectdefines/`)

No `_projectdefines/` folder: skip this whole section, the loop is unchanged. With the folder, **REQUIRED SUB-SKILL:** project-defines (`conformance.md` for obeying the documents, `tracker.md` for the plan file).

| Phase | Added step |
|---|---|
| Espec | Read the Panel of `_projectdefines/IMPLEMENTATION-PLAN.md`, then only the documents the work touches (reading map in `conformance.md`). Rubric rows that come from a document cite its ID (F-xx, S-xx, E-xx, ADR). Add the fixed row **"Tracker updated with status and links"**. |
| Plan | If the request conflicts with an approved document, the first step is a change proposal for the owner (document-first). Do not edit the document and do not add plan items out of order. |
| Execução / QA | Nothing unlisted enters the code (screen, route, table, dependency, env var). QA re-derives the evidence of every conformance row and of the tracker row; a mismatch means 🐞, never ✅. |
| Close | Update the item's row: status, Spec/Plan/QA links, grade, Panel counters and next exact step. ✅ only at 10/10 with re-derived evidence; one commit whose message starts with the item ID. |

When the loop serves a plan item, name the goal folder `<ID> <Title>` (for example `T-007 Login and session`) so the row finds its files.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Resetting the file counter each cycle (`01 Espec` again in cycle 2) | Counter is global to the run — cycle 2 starts wherever cycle 1 left off |
| Grading QA against a rubric written from memory | Rubric = the numbered items from the most recent Espec, verbatim |
| Creating a new date folder every time you touch an already-running loop | Reuse the existing date+goal folder; only fresh demands get a fresh date |
| Letting the loop run past its Orçamento (2 cycles by default, 5 at most) unattended | Hard stop, hand off to the owner |
| Another session or loop works in the same repo | `scope_check` compares with the newest plan, which may be theirs. Commit by path (never `git add -A`), check `git status` before each batch, never edit the other loop's files, and expand your `Scope:` only for your own files |
| Leaving earlier loops uncommitted without expanding `Scope:` | `scope_check.py` compares against the newest plan; expand its `Scope:` or commit each loop before starting the next |
| Treating a closed loop's 10/10 as covering later additions | Reopen with a new Espec whose rubric names the new material; the old grade stays valid only for the old rubric |
| Skipping Brainstorm because "the ask is obvious" | It still runs once — it's what the Socratic Gate already requires before any build |
| Discovering mid-Execução that a real-environment proof runs third-party code the agent may not run | List those steps in Brainstorm and agree `!` or a temporary exact-command rule up front; remove the rule at close |
| Proving "nothing changed" with one `git status`, in a repo other sessions also touch | Timestamp marker + `git status --porcelain` snapshots before/after + `find -newer`; attribute every difference (who is the file's only writer, does it appear in the transcript) before grading |
