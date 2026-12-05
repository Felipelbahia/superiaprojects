"""Guards the independent-context design of the execution-loop skill.

Run from the 0 Padrões root: python3 -m unittest discover -s .agents/scripts/tests -p "test_execution_loop_skill.py"
Reads the skill files only; nothing is written.
"""

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2] / "skills"
LOOP = SKILLS / "execution-loop" / "SKILL.md"
REVIEW = SKILLS / "execution-loop" / "independent-review.md"
HAIKU = SKILLS / "opus-haiku" / "SKILL.md"

MAX_LINES = 170
PHASES = ["Brainstorm", "Espec", "Revisão da rubrica", "Plan", "Execução", "QA", "Debug", "Espec do ciclo 2"]
CLASSES = ["erro", "inconsistência", "excesso", "falta de reuso", "lacuna de evidência"]
SEVERITIES = ["bloqueia", "sugestão"]
LENS_SKILLS = ["ponytail-review", "oss-scout", "code-review-checklist", "deliverable-verification",
               "conferencia-por-amostra", "geral-anti-slop"]
# Text that contradicts the design: the main session grading or diagnosing on its own.
FORBIDDEN = ["strong model diagnoses", "stays on the strong model", "Review on the strong model",
             "keeps Brainstorm, Espec, Plan, QA and Debug", "reviews and grades", "plans and reviews",
             "Debug only exists for cycles that failed QA",
             "for mechanical items, run the repository's verification script"]
REMOVED_RULE = ["Closing test", "closing test", "closing rule", "Fechamento", "NN Debug base", "graded item",
                "20 or fewer", "numstat", "Base sha"]
SIZE_EXCEPTIONS = re.compile(r"small loop|por porte|only for large", re.IGNORECASE)
# One anchor per prompt; each must live only in independent-review.md.
PROMPT_ANCHORS = ["You are an independent reviewer", "independent rubric reviewer", "independent debug investigator"]


def section(text: str, heading: str) -> str:
    """Body of the `## heading` section (up to the next `## `), or ''."""
    m = re.search(rf"^## {re.escape(heading)}.*?$(.*?)(?=^## |\Z)", text, re.DOTALL | re.MULTILINE)
    return m.group(1) if m else ""


def closing_words(text: str) -> list[str]:
    return [w for w in REMOVED_RULE if w in text]


def too_long(text: str) -> bool:
    return len(text.splitlines()) > MAX_LINES


# Skills of a SIP hub outside the kit. The SIP pointers (`.agents/skills/sip-*`) are gitignored, so a clean clone has
# neither pointer nor hub: there the name is accepted as declared here. With the pointer on disk the hub must resolve it.
EXTERNAL = {"geral-anti-slop": "sip-marketing"}


def missing_named_skills(text: str, resolve, skills: Path = SKILLS) -> list[str]:
    """Skills named in `text` that exist nowhere: not local, not resolved, not an EXTERNAL one on a machine without its SIP."""
    names = set(re.findall(r"(?:skill|SUB-SKILL:\*\*) `?([a-z0-9]+(?:-[a-z0-9]+)+|[a-z]+)`?(?=[\s,.;)|])", text))
    names -= {"defines", "that", "the", "to", "or", "here"}
    names |= {"oss-scout", "webapp-testing", "ponytail-review", "geral-anti-slop", "opus-haiku"} & set(
        re.findall(r"`([a-z0-9-]+)`", text))
    missing = []
    for name in sorted(names):
        if (skills / name / "SKILL.md").exists() or f"/{name}/SKILL.md" in resolve(name):
            continue
        if name in EXTERNAL and not (skills / EXTERNAL[name] / "SKILL.md").exists():
            continue
        missing.append(name)
    return missing


def table_phases(body: str) -> list[str]:
    """First cell of every data row of the markdown table in `body`, header and separator skipped."""
    cells = [line.split("|")[1].strip() for line in body.splitlines() if line.startswith("|")]
    return [c for c in cells if c and not c.startswith("-") and c != "Phase"]


class ExecutionLoopSkillTest(unittest.TestCase):
    def setUp(self):
        self.loop = LOOP.read_text(encoding="utf-8")
        self.review = REVIEW.read_text(encoding="utf-8") if REVIEW.exists() else ""
        self.haiku = HAIKU.read_text(encoding="utf-8")

    def test_review_file_exists(self):
        self.assertTrue(REVIEW.exists(), "independent-review.md is missing")

    def test_context_per_phase_table_has_all_phases(self):
        body = section(self.loop, "Context per phase")
        self.assertTrue(body, "section '## Context per phase' is missing")
        self.assertEqual(table_phases(body), PHASES)

    def test_phase_check_catches_every_deleted_row(self):
        """Mutation proof: delete each data row in a copy of the table; the check must notice."""
        body = section(self.loop, "Context per phase")
        lines = body.splitlines()
        data_rows = [i for i, line in enumerate(lines) if line.startswith("|") and line.split("|")[1].strip() in PHASES]
        self.assertEqual(len(data_rows), len(PHASES))
        for i in data_rows:
            mutated = "\n".join(line for j, line in enumerate(lines) if j != i)
            self.assertNotEqual(table_phases(mutated), PHASES, f"deleting row {lines[i][:30]!r} went unnoticed")

    def test_model_rule_is_haiku_only_in_execucao(self):
        """Owner, 2026-12-04: only Execução writes on Haiku; every other phase and subagent uses the session model."""
        reader = (SKILLS / "execution-loop" / "reader-briefing.md").read_text(encoding="utf-8")
        for name, text in (("SKILL", self.loop), ("review", self.review), ("reader", reader), ("opus-haiku", self.haiku)):
            self.assertNotIn("sonnet", text.lower(), f"{name} still names sonnet")
        rule = "Only the writing of Execução runs on Haiku; every other phase and subagent runs on the session model"
        self.assertEqual((self.loop + self.review).count(rule), 1)
        self.assertIn(rule, section(self.loop, "Context per phase"))

    def test_classes_severities_and_lens_skills(self):
        for word in CLASSES + SEVERITIES + LENS_SKILLS:
            self.assertIn(word, self.review, f"{word!r} missing from independent-review.md")

    def test_prompts_live_only_in_review_file(self):
        for anchor in PROMPT_ANCHORS:
            self.assertIn(anchor, self.review, f"prompt {anchor!r} missing from independent-review.md")
            self.assertNotIn(anchor, self.loop, f"prompt {anchor!r} duplicated in SKILL.md")

    def test_espec_template_declares_type(self):
        self.assertRegex(self.loop, r"```markdown\nTipo:")

    def test_no_contradicting_text_in_either_skill(self):
        for name, text in (("execution-loop", self.loop), ("opus-haiku", self.haiku)):
            for phrase in FORBIDDEN:
                self.assertNotIn(phrase, text, f"{name} still says {phrase!r}")

    def test_no_closing_exception_remains(self):
        """The owner removed the 'small fix closes without QA' rule: none of its vocabulary may come back."""
        for name, text in (("execution-loop", self.loop), ("independent-review", self.review)):
            for gone in REMOVED_RULE:
                self.assertNotIn(gone, text, f"{name} still has {gone!r} from the removed closing rule")

    def test_closing_path_reopens_only_for_items_below_10(self):
        body = section(self.review, "After the reviewer returns")
        for anchor in ("Any item below 10", "inbox/MELHORIA-NNN", "not analyzed"):
            self.assertIn(anchor, body, f"anchor {anchor!r} missing from the closing path")

    def test_no_size_exception_for_independent_qa(self):
        self.assertIsNone(SIZE_EXCEPTIONS.search(self.loop))

    def test_skill_stays_short(self):
        lines = len(self.loop.splitlines())
        self.assertLessEqual(lines, MAX_LINES, f"SKILL.md has {lines} lines (cap {MAX_LINES})")

    # --- Cheaper loop: scoped QA input, QA writes tests, sugestão never opens a cycle, 2-cycle budget ---

    def test_espec_rubric_has_evidence_column(self):
        self.assertRegex(self.loop, r"\| # \| Req \| Item \| Critério de aceite \| Evidência \|")

    def test_qa_input_is_scoped_by_the_evidence_column(self):
        body = section(self.review, "Inputs (the QA reviewer gets this and nothing else)")
        for anchor in ("Evidência", "diff of the cycle"):
            self.assertIn(anchor, body)
        for gone in ("Paths of the deliverables",):
            self.assertNotIn(gone, body, f"QA input still hands over {gone!r}")

    def test_qa_always_sees_what_the_executor_did_and_checks_it(self):
        body = section(self.review, "Inputs (the QA reviewer gets this and nothing else)")
        for anchor in ("Execução log", "alegação do autor", "every claim", "executor"):
            self.assertIn(anchor, body)
        self.assertIn("every claim", section(self.review, "Prompts"))
        self.assertIn("Execução log", self.loop.split("## Context per phase")[1].split("## Implementation")[0])

    def test_qa_writes_tests_but_never_production_code(self):
        body = section(self.review, "Tests the QA writes")
        for anchor in ("never edits production code", "full suite", "exit code"):
            self.assertIn(anchor, body)

    def test_debug_input_is_scoped(self):
        body = section(self.review, "Debug scope")
        for anchor in ("objective", "failing rows", "bloqueia", "Execução"):
            self.assertIn(anchor, body)

    def test_sugestao_goes_to_inbox_and_never_opens_a_cycle(self):
        for name, text in (("execution-loop", self.loop), ("independent-review", self.review)):
            for old in ("or any `sugestão`", "or the QA has a `sugestão`", "any `sugestão` finding",
                        "any `sugestão` exists", "every FAZER", "FAZER / NÃO FAZER", "FAZER or NÃO FAZER"):
                self.assertNotIn(old, text, f"{name} still lets a sugestão open a cycle: {old!r}")
        self.assertIn("inbox/MELHORIA-", self.review)
        self.assertIn("inbox/MELHORIA-", self.loop)

    def test_cycle_budget_is_two_by_default(self):
        self.assertIn("Orçamento", self.loop)
        self.assertRegex(self.loop, r"2 cycles")
        self.assertIn("aceito pelo dono", self.loop)

    # --- Loop oriented to the ask: confirmed requirements, delta cycles, cheap gate before the QA ---

    def test_brainstorm_ends_with_confirmed_requirements_that_reach_the_qa(self):
        self.assertIn("Requisitos confirmados", self.loop)
        self.assertIn("every R", self.loop)
        self.assertIn("Requisitos confirmados", section(self.review, "Inputs (the QA reviewer gets this and nothing else)"))
        self.assertIn("Requisitos confirmados", section(self.review, "Prompts"))

    def test_later_cycles_are_a_delta(self):
        self.assertIn("Delta", self.loop)
        for anchor in ("failing items", "unchanged", "not re-graded"):
            self.assertIn(anchor, self.loop)

    def test_qa_is_dispatched_only_after_the_mechanical_gate_is_green(self):
        self.assertRegex(self.loop, r"QA is dispatched only after the mechanical gate is green")

    def test_side_material_stays_in_side_files(self):
        self.assertNotIn("Define three confidence labels", self.loop)
        self.assertIn("reader-briefing.md", self.loop)
        self.assertTrue((SKILLS / "execution-loop" / "reader-briefing.md").exists())

    def test_cycle_two_espec_is_a_correction_table_and_replaces_the_plan(self):
        body = self.loop[self.loop.index("**Delta (cycle 2 onward):**"):]
        body = body[:body.index("\n\n")]
        for anchor in ("| Item | Causa | Correção | Teste que prova |", "no separate Plan", "never restates"):
            self.assertIn(anchor, body)
        self.assertNotIn("the new decisions", body)

    def test_later_qa_reruns_every_check_and_a_regression_drops_the_grade(self):
        body = self.loop[self.loop.index("**Delta (cycle 2 onward):**"):]
        body = body[:body.index("\n\n")]
        for anchor in ("every automated check", "tests written in earlier cycles", "regression", "loses its 10"):
            self.assertIn(anchor, body)

    # --- Senior review (2026-12-04): gaps a non-coder owner would miss ---

    def test_1_test_tampering_blocks_and_qa_tests_are_frozen(self):
        body = section(self.review, "Test tampering")
        for anchor in ("deleted, skipped or loosened", "bloqueia", "test count", "frozen", "owner"):
            self.assertIn(anchor, body)

    def test_1b_a_test_count_drop_has_the_same_way_out_as_tampering(self):
        """Owner, 2026-12-04: 2 tests replaced by 1 by the owner's decision; the count rule needs the Decisões way out."""
        body = section(self.review, "Test tampering")
        self.assertIn("or dropped the test count below the Opening baseline is `bloqueia`, unless the Decisões", body)

    def test_when_to_skip_the_loop(self):
        """Owner, 2026-12-04: a change a test fully decides goes direct (test first); the loop is for independent judgment."""
        body = section(self.loop, "When to Use")
        for anchor in ("a test fully decides", "test failing first", "independent judgment"):
            self.assertIn(anchor, body)

    def test_runtime_without_subagents(self):
        body = section(self.loop, "Context per phase")
        for anchor in ("No subagents in the runtime", "new session", "never in the same conversation"):
            self.assertIn(anchor, body)

    def test_2_a_new_qa_test_must_be_able_to_fail(self):
        body = section(self.review, "Tests the QA writes")
        for anchor in ("fails on the sha base", "mutation", "does not count"):
            self.assertIn(anchor, body)

    def test_3_4_opening_records_sha_base_baseline_and_a_complete_diff(self):
        body = self.loop[self.loop.index("**Opening"):]
        body = body[:body.index("\n\n")]
        for anchor in ("sha base", "baseline", "failing tests by name", "test count", "git diff --name-status <sha base>",
                       "git status --porcelain", "untracked", "Scope:"):
            self.assertIn(anchor, body)
        self.assertIn("*Opening*", section(self.review, "Inputs (the QA reviewer gets this and nothing else)"))

    def test_5_code_with_something_runnable_has_a_real_run_item(self):
        self.assertIn("real run", self.loop)
        self.assertIn("Brainstorm example", self.loop)

    def test_6_code_lens_checks_secrets_env_and_new_dependencies(self):
        lens = section(self.review, "Lenses")
        for anchor in ("env_diff_check.py", "secret", "new dependency"):
            self.assertIn(anchor, lens)

    def test_7_brainstorm_lists_irreversible_operations(self):
        for anchor in ("irreversible", "backup", "way back"):
            self.assertIn(anchor, self.loop)

    def test_8_a_nine_is_never_accepted_on_security_data_or_regression(self):
        self.assertIn("never on security, data or a regression", self.loop)

    def test_9_no_commit_during_the_loop(self):
        self.assertIn("No commit during the loop", self.loop)
        self.assertNotIn("commit only if both are green", self.loop)

    def test_10_owner_sees_it_working_before_the_loop_closes(self):
        body = self.loop[self.loop.index("**Close"):]
        body = body[:body.index("\n\n")]
        for anchor in ("Brainstorm example", "owner", "acceptance"):
            self.assertIn(anchor, body)

    def test_11_known_limit_is_written(self):
        self.assertIn("known limit", self.loop)

    # --- Loop 2026_12_04 "Execution Loop Enxuto e Confiável", cycle 2 (06 Espec) ---

    def test_every_named_skill_exists(self):
        import subprocess, sys
        script = SKILLS.parent / "scripts" / "resolve_skill.py"
        resolve = lambda n: subprocess.run([sys.executable, str(script), n], capture_output=True, text=True).stdout
        self.assertEqual(missing_named_skills(self.loop + self.review, resolve), [])

    # --- MELHORIA-002 (sugestões do loop 2026_12_04) ---

    def test_named_skills_hold_without_the_hubs(self):
        """B3: a clean clone has no SIP hubs on disk; the check must still pass (resolver finds nothing)."""
        import tempfile
        with tempfile.TemporaryDirectory() as clone:  # a clean clone: kit skills present, no sip-* pointer, no hub
            fake = Path(clone)
            for d in SKILLS.iterdir():
                if (d / "SKILL.md").exists() and not d.name.startswith("sip-"):
                    (fake / d.name).mkdir()
                    (fake / d.name / "SKILL.md").touch()
            self.assertEqual(missing_named_skills(self.loop + self.review, lambda n: "", fake), [])
        self.assertEqual(missing_named_skills("skill `no-such-skill-x` here", lambda n: ""), ["no-such-skill-x"])
        if (SKILLS / "sip-marketing" / "SKILL.md").exists():  # this machine has the SIP: a missing hub skill is caught
            self.assertEqual(missing_named_skills("skill `geral-anti-slop` here", lambda n: ""), ["geral-anti-slop"])

    def test_b1_no_find_newer_anywhere(self):
        self.assertNotIn("-newer", self.loop)

    def test_b2_cycle_diff_is_defined_in_the_opening(self):
        opening = self.loop[self.loop.index("**Opening"):]
        opening = opening[:opening.index("\n\n")]
        for anchor in ("cycle's diff", "git hash-object"):
            self.assertIn(anchor, opening)

    def test_b6_aceite_is_a_named_phase(self):
        names = [l for l in self.loop.splitlines() if l.startswith("Phase names")][0]
        self.assertIn("`Aceite`", names)
        core = section(self.loop, "Core Pattern")
        self.assertIn("Aceite", core[:core.index("```", core.index("```") + 3)])

    def test_b7_every_bloqueia_fails_an_item(self):
        self.assertIn("always fails at least one item", self.review)

    def test_a13_guards_catch_a_mutation(self):
        """The three regression guards passed on the sha base; prove each one can fail."""
        self.assertTrue(closing_words("A Closing test lets it skip QA."))
        self.assertTrue(SIZE_EXCEPTIONS.search("Only for large loops."))
        self.assertTrue(too_long("x\n" * (MAX_LINES + 1)))
        self.assertFalse(closing_words(self.loop) or closing_words(self.review))
        self.assertFalse(too_long(self.loop))

    def test_a14_deliverable_verification_quotes_the_loop(self):
        dv = (SKILLS / "deliverable-verification" / "SKILL.md").read_text(encoding="utf-8")
        line = [l for l in dv.splitlines() if "*Who grades*" in l][0]
        quoted = re.findall(r'"([^"]+)"', line)
        self.assertTrue(quoted, "no quoted phrase of the loop")
        for q in quoted:
            self.assertIn(q, self.loop, f"deliverable-verification quotes {q!r}, absent from execution-loop")

    def test_a15_executor_tests_must_be_able_to_fail(self):
        self.assertIn("every test the executor added", section(self.review, "Tests the QA writes"))

    def test_scenario1_false_claim_classes(self):
        inputs = section(self.review, "Inputs (the QA reviewer gets this and nothing else)")
        for anchor in ("contradicts is `erro`", "no matching change is `lacuna de evidência`",
                       "nobody claimed is `inconsistência`"):
            self.assertIn(anchor, inputs)

    def test_debug_gets_confirmed_requirements(self):
        self.assertIn("Requisitos confirmados", section(self.review, "Debug scope"))
        prompt = self.review[self.review.index("**Debug investigator**"):]
        self.assertIn("Requisitos confirmados", prompt[:prompt.index("```", prompt.index("```") + 3)])
        row = [l for l in section(self.loop, "Context per phase").splitlines() if l.startswith("| Debug")][0]
        self.assertIn("Requisitos confirmados", row)

    def test_one_diff_definition(self):
        self.assertNotIn("-newer", self.review)
        opening = self.loop[self.loop.index("**Opening"):]
        opening = opening[:opening.index("\n\n")]
        for anchor in ("git diff --name-status <sha base>", "snapshot", "outside the `Scope:`", "previous QA"):
            self.assertIn(anchor, opening)
        self.assertIn("Opening", section(self.review, "Inputs (the QA reviewer gets this and nothing else)"))

    def test_review_has_no_plan_in_delta(self):
        self.assertNotIn("through Plan", self.review)

    def test_owner_records_never_go_into_the_qa_file(self):
        for bad in ("in the QA as", "to that QA file", "last QA file"):
            self.assertNotIn(bad, self.loop)
        self.assertIn("NN Aceite.md", self.loop)

    def test_orphan_bloqueia_and_missing_baseline(self):
        self.assertIn("no rubric item of its own", self.review)
        self.assertIn("No baseline recorded", self.loop)


if __name__ == "__main__":
    unittest.main()
