"""Contract tests for the delivery-quality-gate skill (SPEC-0075)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


REPOSITORY_ROOT = next(
    p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file()
)
ENGINEERING = REPOSITORY_ROOT / "skills" / "engineering"
SKILL_ROOT = ENGINEERING / "delivery-quality-gate"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class DeliveryQualityGateContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.skill = read(SKILL_ROOT / "SKILL.md")
        self.tools = read(SKILL_ROOT / "references" / "tool-defaults.md")
        self.report = read(SKILL_ROOT / "references" / "delivery-report.md")

    def test_skill_is_registered_everywhere(self) -> None:
        # AC-001
        self.assertIn("name: delivery-quality-gate", self.skill)
        self.assertNotIn("disable-model-invocation", self.skill)
        self.assertTrue((SKILL_ROOT / "agents" / "openai.yaml").is_file())
        plugin = json.loads(read(REPOSITORY_ROOT / ".claude-plugin" / "plugin.json"))
        self.assertIn("./skills/engineering/delivery-quality-gate", plugin["skills"])
        compatibility = json.loads(
            read(REPOSITORY_ROOT / "distribution" / "skill-compatibility.json")
        )
        self.assertIn("delivery-quality-gate", json.dumps(compatibility))
        link = "(./skills/engineering/delivery-quality-gate/SKILL.md)"
        self.assertIn(link, read(REPOSITORY_ROOT / "README.md"))
        self.assertIn(
            "(./delivery-quality-gate/SKILL.md)", read(ENGINEERING / "README.md")
        )
        self.assertTrue(
            (REPOSITORY_ROOT / "docs" / "engineering" / "delivery-quality-gate.md").is_file()
        )

    def test_delivery_workflows_call_the_gate(self) -> None:
        # AC-001
        for name in ("implement", "implement-spec", "ask-matt"):
            with self.subTest(skill=name):
                self.assertIn("delivery-quality-gate", read(ENGINEERING / name / "SKILL.md"))

    def test_checks_are_found_or_recorded_in_the_project(self) -> None:
        # AC-002
        self.assertIn("use it unchanged", self.skill)
        self.assertIn("existing build system", self.skill)
        self.assertIn("`scripts/check`", self.skill)
        self.assertIn("README", self.skill)

    def test_existing_warnings_question_has_no_baseline(self) -> None:
        # AC-003
        self.assertIn("**Existing warnings.**", self.skill)
        self.assertIn("Never record a baseline", self.skill)
        self.assertIn("only the files this change", self.skill)
        self.assertIn("Skip this question when there are no pre-existing", self.skill)
        self.assertIn("Never reuse an answer", self.skill)

    def test_functional_tests_and_hardware_question(self) -> None:
        # AC-004
        self.assertIn("at least one automated test", self.skill)
        self.assertIn("whole test suite passes", self.skill)
        self.assertIn("reproduces the bug", self.skill)
        self.assertIn("**Hardware.**", self.skill)
        self.assertIn("`validate-on-device`", self.skill)
        self.assertIn("neither talks to nor", self.skill)

    def test_report_lists_four_checks_and_blocks_incomplete_work(self) -> None:
        # AC-005
        for row in ("Functional tests", "Lint", "Typecheck", "Format"):
            with self.subTest(row=row):
                self.assertIn(f"| {row} |", self.report)
        self.assertIn("all four rows are `PASS`", self.report)
        self.assertIn("`formatter-governance`", self.skill)
        self.assertIn("do not report the delivery as complete", self.skill)

    def test_default_tools_and_install_consent(self) -> None:
        # AC-006
        for language, tool in (
            ("Python", "ruff"),
            ("Python", "mypy"),
            ("C#", "dotnet format"),
            ("C#", "dotnet build"),
            ("C/C++ firmware", "cppcheck"),
            ("C/C++ firmware", "-fsyntax-only"),
            ("TypeScript/JavaScript", "eslint"),
            ("TypeScript/JavaScript", "tsc --noEmit"),
        ):
            with self.subTest(language=language, tool=tool):
                row = next(
                    line for line in self.tools.splitlines() if line.startswith(f"| {language} ")
                )
                self.assertIn(tool, row)
        self.assertIn("A project\nsetting always wins", self.tools)
        self.assertIn("ask the user before running", self.skill)
        self.assertIn("error message verbatim", self.skill)
        self.assertIn("`BLOCKED`", self.skill)


if __name__ == "__main__":
    unittest.main()
