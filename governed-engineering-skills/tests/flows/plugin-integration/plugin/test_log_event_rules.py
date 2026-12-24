"""Contract tests for the log and event rules (SPEC-0083)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
ENGINEERING = REPOSITORY_ROOT / "skills" / "engineering"
RULES = ENGINEERING / "tdd" / "references" / "log-and-event.md"


def read(path: Path) -> str:
    return re.sub(r"[ \n]+", " ", path.read_text(encoding="utf-8"))


class LogAndEventRulesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = read(RULES)

    def assert_says(self, text: str, *phrases: str) -> None:
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_log_and_event_have_different_readers(self) -> None:
        # AC-024, AC-025
        self.assert_says(
            self.rules,
            "| Reader | a person | another system or program |",
            "always, for every feature this change adds or edits",
            "only when the product already has an event mechanism",
            "never add one for testing",
            "text only, no codes",
            "Features this change does not touch keep the log they have",
        )

    def test_three_levels(self) -> None:
        # AC-024
        self.assert_says(
            self.rules,
            "**Info**: something normal happened",
            "**Warning**: something abnormal happened, but the product continues",
            "**Error**: a function failed",
            "Keep any extra level the project already has",
            "both have the same level",
        )

    def test_one_log_module(self) -> None:
        # AC-027
        self.assert_says(
            self.rules,
            "The log is one module of its own",
            "never writes to the output directly",
            "use it and never add a second one",
            "whatever its name and wherever it sends the lines, such as Ethernet",
            "create it in the first change that adds or edits a feature",
            "only calls `printf` or `print` has no log module",
            "The new module writes to the same place as before",
            "lines of features this change does not touch stay as they are",
            "Results the program shows its user are not log",
            "A log failure never stops the product",
        )

    def test_an_existing_log_module_keeps_its_ways(self) -> None:
        # AC-035
        self.assert_says(
            self.rules,
            "Use its own level names",
            "which levels are filtered out",
            "which levels stop or restart the product",
            "take the level from the call",
            "the same function and the same order of text, field names and values",
            "replace an error code with its cause",
            "length limit",
            "Before:",
            "After:",
        )

    def test_log_interface_is_discussed_with_project_facts(self) -> None:
        # AC-025, AC-030, AC-031
        self.assert_says(
            self.rules,
            "Discuss the module in the change's SPEC when the project gets its first one",
            "again only when its interface, line format or output changes",
            "Flash, RAM and CPU left",
            "every output it has",
            "it can be shared with another feature",
            "one complete proposal",
            "at least three options for the output only",
            "is full, when power is lost and when it cannot be written",
            "where the time comes from",
            "A test proves the existing communication still works",
            "let the user decide",
            "Never skip the log on your own",
        )

    def test_log_lines_are_readable(self) -> None:
        # AC-023, AC-030
        self.assert_says(
            self.rules,
            "One line says one thing",
            "key values with units",
            "the cause, the effect and what to do",
            "Follow the project's existing language and format",
            "Never write to the output inside an interrupt or a high-rate loop",
            "Good:",
            "Bad:",
            "The change's SPEC lists every log line it adds or edits",
            "The list is also what the tests expect",
        )

    def test_a_flapping_condition_is_one_condition(self) -> None:
        # AC-031
        self.assert_says(
            self.rules,
            "switches back and forth quickly",
            "one ongoing condition",
            "stable for a set time",
            "Write both times in the SPEC",
        )

    def test_details_found_by_the_simulation(self) -> None:
        # AC-019, AC-031
        self.assert_says(
            self.rules,
            "such as a rejected command",
            "covers every line that repeats with the condition",
        )

    def test_event_definition_table(self) -> None:
        # AC-024
        self.assert_says(
            self.rules,
            "a code that is never reused for another meaning",
            "a level, a meaning, parameters with units, and when it is sent",
            "one event definition table",
            "update it in the same change",
        )

    def test_how_events_and_logs_are_compared(self) -> None:
        # AC-021, AC-028, AC-031
        self.assert_says(
            self.rules,
            "check the events by code, level, parameters and order",
            "also check the new and edited log lines",
            "check the log by whole line (level, text and values), order and number of lines",
            "One line too many or too few is a failure",
            "Compare the time only in tests about time",
            "against an allowed range",
            "still record each line as a log line",
            "change the test's expected line first",
        )

    def test_other_skills_use_the_rules(self) -> None:
        # AC-023, AC-029
        review = read(ENGINEERING / "code-review" / "SKILL.md")
        self.assert_says(
            review,
            'call the Skill tool with "tdd"',
            "bypasses the log module",
            "event definition table",
        )
        device = read(ENGINEERING / "validate-on-device" / "SKILL.md")
        self.assert_says(
            device,
            "`expect` and `forbid` are regular expressions",
            "also expect the new and edited log lines",
            "the project's own events",
            "When it has no events, use its log",
            "Keep `VAL_` lines for statistics and high-rate measurements",
            "Warning and Error lines you did not expect",
        )


if __name__ == "__main__":
    unittest.main()
