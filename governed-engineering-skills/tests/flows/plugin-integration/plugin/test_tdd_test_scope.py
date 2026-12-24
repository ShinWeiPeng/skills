"""Contract tests for the tdd test-scope rules (SPEC-0083)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
ENGINEERING = REPOSITORY_ROOT / "skills" / "engineering"


def read(path: Path) -> str:
    """The file's text with line wrapping removed, so a phrase may span lines."""
    return re.sub(r"[ \n]+", " ", path.read_text(encoding="utf-8"))


def section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    body = text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
    return re.sub(r"[ \n]+", " ", body)


class RulesTestCase(unittest.TestCase):
    def assert_says(self, text: str, *phrases: str) -> None:
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


class TddTestScopeContractTests(RulesTestCase):
    def setUp(self) -> None:
        self.section = section(ENGINEERING / "tdd" / "SKILL.md", "Test scope")

    def test_user_picks_the_scope_once_before_coding(self) -> None:
        # AC-001, AC-002, AC-004
        self.assert_says(
            self.section,
            "**All** (always recommend this one)",
            "**Key features**",
            "**By dependency**",
            "Before writing any code, ask the user",
            "how many tests exist today, how many features they cover, and how many tests you would add",
            "Ask once per change",
            "write the answer into the change's SPEC",
            "during the loop and at delivery",
            "never in a long-lived project file",
        )

    def test_one_message_and_one_reply(self) -> None:
        # AC-016, AC-031
        self.assert_says(
            self.section,
            "Put the question and the feature table in the same message",
            "start without waiting for another reply",
            "what to check and which missing tests to add",
            "in a single reply",
            "do not ask about their seams",
        )

    def test_a_feature_is_tested_from_its_entry_point(self) -> None:
        # AC-015, AC-017
        self.assert_says(
            self.section,
            "An entry point is where a user or another program starts using a feature",
            "a timer",
            "uses it the way the user does",
            "`partly tested`",
            "treat it like a feature with no test",
            "`not tested on real hardware`",
        )

    def test_all_adds_the_missing_tests_first(self) -> None:
        # AC-012, AC-014
        self.assert_says(
            self.section,
            "Add the missing tests before changing the code",
            "Commit them separately from the change",
            "cannot be tested even with a fake unless the program changes first",
            "list it with the reason",
        )

    def test_the_other_two_scopes_list_features(self) -> None:
        # AC-005, AC-007, AC-013, AC-017
        self.assert_says(
            self.section,
            "list every feature",
            "used often",
            "loses data or is unsafe when it breaks",
            "many features depend on it",
            "follow the callers of the changed code all the way up to the entry points",
            "Adding a test is never required",
            "reported as `not checked`",
        )
        self.assertNotIn("direct callers", self.section)

    def test_limits_of_the_answer(self) -> None:
        # AC-031: found by the second user simulation
        self.assert_says(
            self.section,
            "Recording the answer and the evidence needs no new 開始執行",
            "What this change itself adds or edits always gets a test",
            "or part of what the user sees is not checked",
            "already gave for this change",
        )

    def test_refactor_recommends_all_with_the_reason(self) -> None:
        # AC-008
        self.assert_says(self.section, "For a refactor", "hardest to predict")

    def test_intended_behaviour_changes_are_listed_before_tests_change(self) -> None:
        # AC-009
        self.assert_says(
            self.section,
            "deliberately changes an existing behaviour",
            "list each such behaviour in the SPEC",
            "Change the old test's expected value first",
            "then change the code",
        )


class TddEvidenceContractTests(RulesTestCase):
    def test_tests_record_their_evidence(self) -> None:
        # AC-021, AC-022
        evidence = section(ENGINEERING / "tdd" / "SKILL.md", "Log, events and evidence")
        self.assert_says(
            evidence,
            "[references/log-and-event.md](references/log-and-event.md)",
            "what was sent, every reply, every event and every log line, each with its time",
            "`test-record.md`",
            "An item without evidence never counts as passed",
        )

    def test_new_test_positions_are_confirmed_with_the_spec(self) -> None:
        # AC-031
        seams = section(ENGINEERING / "tdd" / "SKILL.md", "Seams: where tests go")
        self.assert_says(seams, "in the SPEC", "confirming the SPEC confirms them")


class TestScopeRouterAndDocsTests(RulesTestCase):
    def test_ask_matt_covers_discussion_and_delivery(self) -> None:
        # AC-010, AC-030, AC-031
        path = ENGINEERING / "ask-matt" / "SKILL.md"
        self.assert_says(
            section(path, "Before 開始執行"),
            "every log line",
            "log module",
            "only `printf` or `print`",
            "small decisions you made yourself",
            "at the top of the SPEC",
            "A question that a skill tells you to ask is still asked",
        )
        steps = path.read_text(encoding="utf-8").split("## After 開始執行", 1)[1].splitlines()
        self.assertIn(
            "ask the user the test scope", next(s for s in steps if s.startswith("2. `tdd`"))
        )
        gate = next(s for s in steps if s.startswith("3. `delivery-quality-gate`"))
        self.assertIn("chosen test scope", gate)
        self.assertIn("HTML test report", gate)

    def test_docs_pages_describe_the_new_flow(self) -> None:
        # AC-010, AC-012, AC-013, AC-015
        docs = REPOSITORY_ROOT / "docs" / "engineering"
        self.assert_says(
            section(docs / "tdd.md", "Test scope"),
            "**All**",
            "**Key features**",
            "**By dependency**",
            "adds the missing tests",
            "you tick",
            "partly tested",
        )
        self.assert_says(
            section(docs / "tdd.md", "Log and events"), "log module", "`printf`", "event"
        )
        self.assert_says(
            read(docs / "delivery-quality-gate.md"),
            "test scope chosen in the SPEC",
            "HTML test report",
            "Python 3.11",
        )
        self.assert_says(read(docs / "ask-matt.md"), "which features to check")
        self.assert_says(read(docs / "code-review.md"), "log lines")
        self.assert_says(read(docs / "validate-on-device.md"), "the project's own events or log")


if __name__ == "__main__":
    unittest.main()
