"""Contract tests for the ask-matt skill table, delivery order and package cleanup (SPEC-0079)."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
SKILLS = ROOT / "skills"
ASK_MATT = (SKILLS / "engineering" / "ask-matt" / "SKILL.md").read_text(encoding="utf-8")

KEPT = {
    "engineering": {
        "ask-matt",
        "clarify-improvement-proposals",
        "code-review",
        "delivery-quality-gate",
        "diagnosing-bugs",
        "domain-modeling",
        "explain-code-flow",
        "govern-modular-event-architecture",  # removed after SPEC-0077 decides (DEC-038)
        "grill-with-docs",
        "optimizing-performance",
        "pr",
        "prototype",
        "research",
        "retro",
        "spec-governance",
        "tdd",
        "validate-on-device",
    },
    "productivity": {"grill-me", "grilling"},
}
REMOVED = {
    "codebase-design",
    "engineering-risk-routing",
    "formatter-governance",
    "handoff",
    "implement",
    "implement-spec",
    "improve-codebase-architecture",
    "resolving-merge-conflicts",
    "setup-matt-pocock-skills",
    "teach",
    "to-questionnaire",
    "to-spec",
    "to-tickets",
    "triage",
    "verification-ladder",
    "wait-what",
    "wayfinder",
    "wizard",
    "writing-for-agents",
}


def table_section(text: str) -> str:
    return text.split("## Load the skill, then say so", 1)[1].split("## After", 1)[0]


def table_rows(text: str) -> list[tuple[str, list[str]]]:
    rows = []
    for line in table_section(text).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("When", "---"):
            rows.append((cells[0], re.findall(r"`([a-z-]+)`", cells[1])))
    return rows


def table_skills(text: str) -> list[str]:
    return re.findall(r"`([a-z-]+)`", table_section(text))


class AskMattRoutingTests(unittest.TestCase):
    def test_table_routes_every_kept_working_skill(self) -> None:
        routed = set(table_skills(ASK_MATT))
        for skill in (
            "grilling",
            "grill-me",
            "grill-with-docs",
            "domain-modeling",
            "diagnosing-bugs",
            "tdd",
            "delivery-quality-gate",
            "validate-on-device",
            "code-review",
            "explain-code-flow",
            "clarify-improvement-proposals",
            "research",
            "prototype",
            "pr",
            "retro",
            "optimizing-performance",
        ):
            self.assertIn(skill, routed)

    def test_performance_rows(self) -> None:
        """SPEC-0077 REQ-003, DEC-037, DEC-040 (G1)."""
        rows = table_rows(ASK_MATT)
        broken = [skills for when, skills in rows if "broken" in when]
        self.assertEqual(broken, [["diagnosing-bugs"]])
        self.assertFalse(any("slow" in when for when, skills in rows if "broken" in when))
        regression = [(when, skills) for when, skills in rows if "slower" in when]
        self.assertEqual(len(regression), 1)
        when, skills = regression[0]
        for phrase in ("CPU", "RAM", "performance regression", "變慢"):
            self.assertIn(phrase, when)
        self.assertEqual(skills[:2], ["optimizing-performance", "diagnosing-bugs"])
        optimize = [skills for when, skills in rows if "optimize" in when]
        self.assertEqual(optimize, [["optimizing-performance"]])

    def test_first_line_names_the_skill(self) -> None:
        self.assertIn("`使用 skill：<name>`", ASK_MATT)
        self.assertIn("load the skill with the Skill tool", ASK_MATT)

    def test_delivery_order_after_execution_phrase(self) -> None:
        section = ASK_MATT.split("## After 開始執行", 1)[1].split("## ", 1)[0]
        order = [
            "First time in a project only",
            "`tdd`",
            "`delivery-quality-gate`",
            "`validate-on-device`",
            "`code-review`",
            "`pr`",
            "`retro`",
        ]
        positions = [section.index(step) for step in order]
        self.assertEqual(sorted(positions), positions)

    def test_project_conventions(self) -> None:
        self.assertIn("agree the directory structure", ASK_MATT)
        self.assertIn("`.gitignore`", ASK_MATT)
        self.assertIn("Test source code stays in Git", ASK_MATT)


class PackageInventoryTests(unittest.TestCase):
    def test_only_kept_skills_remain(self) -> None:
        for bucket, expected in KEPT.items():
            actual = {p.name for p in (SKILLS / bucket).iterdir() if p.is_dir()}
            self.assertEqual(actual, expected, bucket)
        for bucket in ("misc", "in-progress"):
            folder = SKILLS / bucket
            if folder.exists():
                self.assertEqual([p for p in folder.iterdir() if p.is_dir()], [], bucket)

    def test_plugin_manifest_matches_the_kept_skills(self) -> None:
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        listed = {Path(entry).name for entry in manifest["skills"]}
        self.assertEqual(listed, KEPT["engineering"] | KEPT["productivity"])

    def test_kept_skills_never_mention_removed_skills(self) -> None:
        # Skill references are written as `name`, /name or "name"; plain English verbs such as
        # "implement" or "teach" are not references.
        pattern = re.compile(r"[`/\"](" + "|".join(sorted(REMOVED, key=len, reverse=True)) + r")[`\"\s.,)]")
        for bucket, names in KEPT.items():
            for name in names - {"govern-modular-event-architecture"}:
                for path in (SKILLS / bucket / name).rglob("*"):
                    if path.suffix not in (".md", ".yaml", ".py"):
                        continue
                    match = pattern.search(path.read_text(encoding="utf-8"))
                    with self.subTest(path=str(path.relative_to(ROOT))):
                        self.assertIsNone(match, match and match.group(0))

    def test_no_repeated_governance_header(self) -> None:
        for bucket, names in KEPT.items():
            for name in names - {"govern-modular-event-architecture"}:
                text = (SKILLS / bucket / name / "SKILL.md").read_text(encoding="utf-8")
                for header in (
                    "## Engineering discussion entry",
                    "## Universal SPEC visibility and execution boundary",
                    "## Shared discussion and execution boundary",
                ):
                    self.assertNotIn(header, text, f"{name}: {header}")


if __name__ == "__main__":
    unittest.main()
