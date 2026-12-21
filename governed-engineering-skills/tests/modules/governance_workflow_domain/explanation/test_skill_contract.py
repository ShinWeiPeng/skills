"""Contract tests for the explain-code-flow skill instructions."""

from pathlib import Path
import unittest


ROOT = (
    next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
    / "skills/engineering/explain-code-flow"
)
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")


class ExplainCodeFlowContractTests(unittest.TestCase):
    def test_works_without_architecture_files(self) -> None:
        self.assertIn("no architecture files are required", SKILL)
        for removed in (
            "architecture/manifest.yaml",
            "govern-modular-event-architecture",
            "architecture_cli.py",
            "capability matrix",
        ):
            self.assertNotIn(removed, SKILL)

    def test_reading_levels_are_ordered(self) -> None:
        levels = [
            "Level 0 - System",
            "Level 1 - Flow",
            "Level 2 - Module or symbol",
            "Level 3 - Code region",
        ]
        positions = [SKILL.index(level) for level in levels]
        self.assertEqual(sorted(positions), positions)
        self.assertIn("Expand one level per follow-up", SKILL)

    def test_level_zero_headings_are_in_order(self) -> None:
        headings = [
            "## 1. \u5c08\u6848\u5b9a\u4f4d",
            "## 2. \u67b6\u69cb\u5730\u5716",
            "## 3. \u958b\u767c\u8005\u95b1\u8b80\u5c0e\u89bd",
            "## 4. \u5b8c\u6574\u8cc7\u6599\u6d41\u7d22\u5f15",
            "## 5. \u958b\u767c\u4efb\u52d9\u7d22\u5f15",
            "## 6. \u67b6\u69cb\u8207\u8cc7\u6599\u6d41\u98a8\u96aa",
            "## 7. \u4e0b\u4e00\u5c64\u5c0e\u8b80\u9078\u9805",
        ]
        positions = [SKILL.index(heading) for heading in headings]
        self.assertEqual(sorted(positions), positions)

    def test_other_skills_lead_when_the_goal_is_to_change_code(self) -> None:
        for lead in ("`tdd` leads", "`diagnosing-bugs` leads", "`code-review` leads"):
            self.assertIn(lead, SKILL)

    def test_evidence_labels_and_navigation(self) -> None:
        for label in ("`\u5df2\u78ba\u8a8d`", "`\u63a8\u8ad6`", "`\u5f85\u78ba\u8a8d`"):
            self.assertIn(label, SKILL)
        self.assertIn("### \u7cbe\u7c21\u5c0e\u89bd", SKILL)
        self.assertIn("never invent a line number", SKILL)

    def test_explanation_is_read_only(self) -> None:
        self.assertIn("This skill only reads.", SKILL)


if __name__ == "__main__":
    unittest.main()
