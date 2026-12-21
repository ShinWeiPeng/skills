"""Contract tests for the optimizing-performance skill (SPEC-0077)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


REPOSITORY_ROOT = next(
    p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file()
)
SKILLS = REPOSITORY_ROOT / "skills"
ENGINEERING = SKILLS / "engineering"
SKILL_ROOT = ENGINEERING / "optimizing-performance"
REFERENCES = SKILL_ROOT / "references"
TRIGGER_LINE = "討論設計或改這些模組前，先用 Skill 工具載入 optimizing-performance"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """Return the body of one `## heading` section."""
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


class OptimizingPerformanceSkillTests(unittest.TestCase):
    """AC-001: SKILL.md and its references hold (a)–(f) and no cause-finding method."""

    def setUp(self) -> None:
        self.skill = read(SKILL_ROOT / "SKILL.md")

    def test_skill_is_model_invoked(self) -> None:
        self.assertIn("name: optimizing-performance", self.skill)
        self.assertNotIn("disable-model-invocation", self.skill)
        openai = read(SKILL_ROOT / "agents" / "openai.yaml")
        self.assertIn("display_name:", openai)
        self.assertNotIn("allow_implicit_invocation", openai)

    def test_a_reads_module_goals_before_design_or_code(self) -> None:
        body = section(self.skill, "## Read the module goals first")
        for goal in ("on time", "save CPU", "save RAM", "multi-core speedup"):
            self.assertIn(goal, body)
        self.assertIn("CLAUDE.md", body)
        self.assertIn("references/goal-table.md", body)

    def test_b_prevention_checklists_per_language(self) -> None:
        body = section(self.skill, "## Prevent while writing code")
        self.assertIn("references/firmware-c.md", body)
        self.assertIn("references/python.md", body)
        firmware = read(REFERENCES / "firmware-c.md")
        for item in ("memcpy", "cache", "false sharing", "lock", "priority inversion"):
            self.assertIn(item, firmware)
        python = read(REFERENCES / "python.md")
        for item in ("view", "copy", "pickle", "GIL", "shared_memory"):
            self.assertIn(item, python)

    def test_c_dedicated_optimization_needs_numbers(self) -> None:
        body = section(self.skill, "## Dedicated optimization")
        steps = ["baseline", "Find where", "Change", "Measure again", "Compare"]
        positions = [body.index(step) for step in steps]
        self.assertEqual(sorted(positions), positions)
        self.assertIn('call the Skill tool with "diagnosing-bugs"', body)
        self.assertIn("No before and after numbers, not done", body)
        self.assertIn("only propose", body)

    def test_d_measurement_methods(self) -> None:
        body = section(self.skill, "## Measure")
        self.assertIn("several runs", body)
        firmware = read(REFERENCES / "firmware-c.md")
        for item in ("CPU load", "cycle counter", "worst case"):
            self.assertIn(item, firmware)
        python = read(REFERENCES / "python.md")
        for item in ("perf_counter", "tracemalloc", "peak", "speedup"):
            self.assertIn(item, python)

    def test_e_regression_thresholds_by_goal_type(self) -> None:
        body = section(self.skill, "## Regression check before merge")
        for item in ("10%", "90%", "deadline", "override", "acceptance", "`實機`", "`validate-on-device`"):
            self.assertIn(item, body)

    def test_f_baseline_file_rules(self) -> None:
        body = section(self.skill, "## Baseline")
        self.assertIn("references/baseline.md", body)
        baseline = read(REFERENCES / "baseline.md")
        for item in ("environment", "commit", "Git", ".gitignore"):
            self.assertIn(item, baseline)
        self.assertIn("same commit as the code change", baseline)
        self.assertIn("before the change", baseline)
        self.assertIn("measure the baseline again", baseline)

    def test_no_cause_finding_method(self) -> None:
        text = self.skill + "".join(read(p) for p in REFERENCES.glob("*.md"))
        for word in ("bisect", "hypothes", "feedback loop"):
            self.assertNotIn(word, text.lower())


class GoalTableTemplateTests(unittest.TestCase):
    """AC-002: the CLAUDE.md goal table template."""

    def test_template_columns_trigger_line_and_agents_md(self) -> None:
        template = read(REFERENCES / "goal-table.md")
        self.assertIn(TRIGGER_LINE, template)
        for column in ("Module", "Goal", "Metric", "Threshold override"):
            self.assertIn(column, template)
        for goal in ("on time", "save CPU", "save RAM", "multi-core speedup"):
            self.assertIn(goal, template)
        self.assertIn("AGENTS.md", template)
        self.assertIn("@AGENTS.md", template)


class NewProjectGoalStepTests(unittest.TestCase):
    """AC-004: new projects set goals per module before implementation."""

    def test_new_project_skills_set_goals_per_module(self) -> None:
        for path in (
            SKILLS / "productivity" / "grill-me" / "SKILL.md",
            ENGINEERING / "grill-with-docs" / "SKILL.md",
            ENGINEERING / "ask-matt" / "SKILL.md",
        ):
            text = read(path)
            with self.subTest(path=str(path.relative_to(REPOSITORY_ROOT))):
                self.assertIn("performance goal", text)
                self.assertIn("each module", text)
                self.assertIn("before implementation", text)
                self.assertIn("first step after 開始執行", text)
                self.assertIn("trigger line", text)
                self.assertIn("`optimizing-performance`", text)


class RegistrationTests(unittest.TestCase):
    """REQ-005: the skill is packaged like every promoted skill."""

    def test_skill_is_registered_everywhere(self) -> None:
        plugin = json.loads(read(REPOSITORY_ROOT / ".claude-plugin" / "plugin.json"))
        self.assertIn("./skills/engineering/optimizing-performance", plugin["skills"])
        compatibility = json.loads(
            read(REPOSITORY_ROOT / "distribution" / "skill-compatibility.json")
        )
        self.assertIn("optimizing-performance", compatibility["skills"])
        self.assertIn(
            "(./skills/engineering/optimizing-performance/SKILL.md)",
            read(REPOSITORY_ROOT / "README.md"),
        )
        self.assertIn(
            "(./optimizing-performance/SKILL.md)", read(ENGINEERING / "README.md")
        )
        self.assertTrue(
            (REPOSITORY_ROOT / "docs" / "engineering" / "optimizing-performance.md").is_file()
        )


if __name__ == "__main__":
    unittest.main()
