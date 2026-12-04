# Independent review: QA, rubric review and Debug in a fresh context

Used by `SKILL.md` ("Context per phase", "Who grades"). The author of a deliverable is the worst judge of it: the session remembers what it meant, so it grades what it meant. Whoever grades or investigates runs in a **new subagent** that never sees the conversation. Every reviewer and investigator runs on the model set in *Context per phase* of `SKILL.md`, in every loop, with no size exception.

The reviewer **points, it does not fix**. The main session and the Debug phase deepen and correct.

## Inputs (the QA reviewer gets this and nothing else)

- `Requisitos confirmados` (the owner's order, R1..Rn): the standard of quality. Besides the rubric, the QA reports any R that the delivered work does not meet.
- The rubric from the latest Espec, **verbatim** (numbered items and acceptance criteria).
- The `Tipo:` line of the Espec and the **Decisões** section, so it does not fail an intentional decision.
- The `Evidência` column of each rubric item: the command or test to run and the files to read. Beyond the executed work, **the QA reads only those**; it does not open the whole deliverable.
- What the executor did, always: the diff of the cycle as defined in the *Opening* of `SKILL.md` and the Execução log (`NN Execução.md`), labelled **"alegação do autor"**. The log lists what the executor (the Haiku subagents and the main session) says it did, item by item. The QA checks every claim against the diff and the test run: a claim the diff or a test contradicts is `erro`, a claim with no matching change is `lacuna de evidência`, a change nobody claimed is `inconsistência`. Executed work is never graded from the log alone.
- For fidelity items: the sources. For later cycles: the findings it flagged before (previous `NN QA.md`).
- Never the conversation, the author's own conclusions or scores.

## Tests the QA writes

What a machine can check is checked by a test, not by reading. The QA runs the **full suite** (never only the affected part), and for each mechanical item that has no test yet it writes one in the project's test folder (per its `STANDARDS.md`), so the next cycle re-runs it for free. The grade of a mechanical item is the exit code of that test, quoted. The QA **never edits production code**: a failing test is a finding (`bloqueia`), and Debug and the fix come after. Reading is left for fidelity items and judgment, with a sample.

A new test counts only if it can fail. For new behaviour it fails on the sha base (run it in a `git worktree` of that sha); otherwise the QA shows it failing against a deliberate mutation of the code under test, made in that scratch worktree, never in the working tree. The same proof applies to every test the executor added in the diff. A test that cannot fail does not count, and the item is not graded by it.

## Test tampering

Any diff that deleted, skipped or loosened an existing test (an assert removed, `skip`/`xfail`, a wider tolerance, an expected value changed with no requirement behind it) is `bloqueia`, unless the Decisões of the Espec name it. The tests written by the QA are frozen for the executor: changing them needs the owner's OK. The test count never falls below the baseline recorded at the Opening; a drop is `bloqueia`.

## Debug scope

The investigator gets the **objective**: `Requisitos confirmados` (R1..Rn) and the rubric of the failing items, the **failing rows** and `bloqueia` findings of `NN QA.md`, and **what was done** for them (the `Execução` part of those items and the diff). It does not receive the passing items or the rest of the deliverables.

## Return contract

The reviewer writes the loop's own `NN QA.md` (path given in the briefing) and edits **no other file**. The main session never changes a score or an evidence cell; it records `shasum` of the file on receipt and at close, and both must match. Raw output (suite logs, command dumps) goes into that file or next to it, never into the reply. The reply to the main session is executive: one status line, the totals, the path. Each evidence cell is at most 2 lines; a suite log goes in a file next to `NN QA.md`.

`NN QA.md` has two tables.

```markdown
| # | Nota (0-10) | Evidência |
|---|-------------|-----------|

| # | Classe | Severidade | Onde | Problema | Evidência |
|---|--------|------------|------|----------|-----------|
```

- **Classe:** `erro`, `inconsistência`, `excesso` (code, text or steps nobody needs), `falta de reuso` (a library, skill, SIP or existing project piece that already solves it), `lacuna de evidência` (a claim with nothing behind it).
- **Severidade:** `bloqueia` (an item scores below 10; cite the item; a `bloqueia` always fails at least one item: one with no rubric item of its own, such as tampering, regression or security, fails every item whose files the diff touched, or every item if it touched none; any grade below 10 fails, no exact number is needed) or `sugestão` (does not fail an item and never opens a cycle: at close it goes to an `inbox/MELHORIA-` note).
- **Mechanical items:** the reviewer runs the scripts itself and quotes the output (the script still costs no tokens; it now runs inside the reviewer).
- **Fidelity items:** the claim table `claim | source | verdict (CONFIRMED / CONTRADICTED / UNVERIFIABLE) | exact correction`, at least 8 claims per document, claims of absence included. Any CONTRADICTED claim fails the item. The "exact correction" is an old → new swap of a fact or a word; a change of approach or design is not a correction and is never proposed.

## Lenses (the Espec declares `Tipo:`; the reviewer gets only the lenses that fit)

- **All types:** errors; inconsistencies between parts; excess; reuse of what already exists in the project, in the SIPs or in the skills (`resolve_skill.py`); gaps against the rubric; author claims without evidence.
- **código:** `env_diff_check.py` and a secret search in the diff (keys, tokens, passwords); a new dependency without the owner's approval is `bloqueia`. `ponytail-review` (is every line needed, is it over-engineered), `oss-scout` (a mature library already does this), `code-review-checklist`, tests that cover the risky paths.
- **conteúdo / dados:** `deliverable-verification` (`verify.py`), `conferencia-por-amostra` (data from scraping or an API: stratified sample, divergence rate), `geral-anti-slop`, every number, date, name and quote with a source or marked `[to confirm]`.
- **automação:** native node before a Code node, credentials only in the credential store or `.env`, test sample saved, naming prefix and folders per the project rules.
- **skill / regras:** contradiction with another skill or rule, text duplicated instead of linked, instructions an agent cannot act on, length (`ponytail`: smallest text that works).

## Prompts

**QA reviewer** (fill the `<...>` fields):
```text
You are an independent reviewer. Project: <path>. You did not take part in the work and you have not seen the conversation: judge only what is on disk.
Requisitos confirmados (the owner's words; the work must meet them): <R1..Rn>. Rubric (verbatim): <rubric>. Tipo: <tipo>. Lenses to apply: <lenses>. Decisões of the Espec (intentional, do not fail them): <decisões>.
Evidência per item (commands to run, files to read): <the column>. The diff of the cycle: <diff or command>. The file <Execução log> is "alegação do autor": check every claim against the diff and the test run, and report each claim without a matching change and each change nobody claimed. It is never evidence.
Sources for the fidelity items: <sources, or "none">. From cycle 2 on: the diff list of the previous QA and the findings you flagged before <path of the previous NN QA.md>.
Grade every rubric item 0-10; a score is earned by evidence you re-derived (command output, diff, test run), 10 only if fully met. Do NOT trust the author's conclusions. Actively look for what is missing, wrong, unnecessary or already solved by something that exists.
For fidelity items: pick at least 8 claims spread across the documents (exact texts, numbers, "exists / does not exist"), check each in the source, and include the claim table.
Write <path of NN QA.md> with the grade table and the findings table (columns, classes and severities as in independent-review.md). Describe each problem and its evidence; do not propose a solution or redesign (an exact old → new correction of a fact is allowed). Edit no other file.
Reply with one status line, the totals (items at 10 / below 10, findings by severity) and the file path.
```

**Rubric reviewer** (before the owner approves the Espec):
```text
You are an independent rubric reviewer. You did not see the conversation. Read <00 Brainstorm> (the owner's requirements: the source of truth) and <01 Espec> (the rubric and the Decisões).
For each rubric item say whether the acceptance criterion is verifiable by objective evidence (command, grep, test, diff) or only by opinion; whether it is circular or easy to meet by self-assessment; whether it has no measure ("adequate", "about").
List every requirement or decision in the Brainstorm that has no item, items that overlap or are excess, and contradictions with the Espec or with existing skills. Edit no file; propose no solution.
Reply (about 450 words): one status line; table item | verdict (OK / FRACO / FALTA MEDIDA) | reason; numbered findings with classe, severidade and where; blocking questions.
```

**Debug investigator** (only when an item is below 10):
```text
You are an independent debug investigator. You did not see the conversation. Project: <path>.
Objective: Requisitos confirmados <R1..Rn> and the rubric of the failing items <items>. Failing rows and `bloqueia` findings: <rows of NN QA.md>. What was done for them: <the Execução part of those items and the diff>. Already tried and not to repeat: <list from earlier Debug files>.
Read only that and the files it points to. For each failing item and each `bloqueia` finding: reproduce or confirm it (run the test the QA wrote), find the root cause with evidence, and say what the next Espec rubric should demand, with a command that proves it. Ignore `sugestão` findings.
Write <NN Debug.md>. Edit no other file. Reply with one status line, the root causes in one line each and the file path.
```

## After the reviewer returns (main session)

1. Check the `shasum` of `NN QA.md` and read both tables; do not edit them.
2. Any item below 10 → Debug (investigator above) while the Orçamento lasts; with every item at 10 there is no Debug and the loop closes.
3. The next Espec is written **from `NN Debug.md` and `NN QA.md`, not from memory**, and the fix goes through the Delta (`SKILL.md`, no Plan), Execução and a new independent QA. At close, write one `inbox/MELHORIA-NNN` note with the `sugestão` findings (not analyzed, not started).
4. Every CONTRADICTED claim that a script can check becomes a new check in the repository's verification script.
