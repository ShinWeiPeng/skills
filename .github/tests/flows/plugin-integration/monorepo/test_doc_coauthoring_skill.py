"""doc-coauthoring writing rules and hackmd-note-writer retirement (SPEC-0071 AC-002 to AC-006)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SKILL_DIR = ROOT / "doc-coauthoring/skills/doc-coauthoring"
SKILL = SKILL_DIR / "SKILL.md"
HACKMD = SKILL_DIR / "references/hackmd-output.md"
NOTES = SKILL_DIR / "references/existing-discussion.md"
VALIDATOR = SKILL_DIR / "scripts/validate_hackmd_note.py"


class DocCoauthoringWritingRulesTests(unittest.TestCase):
    def setUp(self):
        self.skill = SKILL.read_text(encoding="utf-8")

    def test_hackmd_rules_live_in_doc_coauthoring(self):
        # AC-002
        self.assertIn("references/hackmd-output.md", self.skill)
        rules = HACKMD.read_text(encoding="utf-8")
        for rule in ("[TOC]", "###### tags:", "MathJax", "validate_hackmd_note.py"):
            self.assertIn(rule, rules)
        self.assertTrue(VALIDATOR.is_file())
        self.assertNotIn("hackmd-note-writer", self.skill)

    def test_validator_accepts_a_note_and_rejects_a_missing_toc(self):
        # AC-002: the moved validator still works from its new location.
        good = "# Title\n\n[TOC]\n\n## Topic\n\nText.\n\n###### tags: `Doc`\n"
        with tempfile.TemporaryDirectory() as temporary:
            for text, expected in ((good, 0), (good.replace("[TOC]\n\n", ""), 1)):
                note = Path(temporary) / "note.md"
                note.write_text(text, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(VALIDATOR), str(note)],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_default_format_follows_example_or_markdown(self):
        # AC-003, AC-004
        for phrase in (
            "example document",
            "plain Markdown",
            "only when the user says the document will be pasted into HackMD",
        ):
            self.assertIn(phrase, self.skill)

    def test_existing_discussion_uses_all_three_stages(self):
        # AC-006
        self.assertIn("references/existing-discussion.md", self.skill)
        notes = NOTES.read_text(encoding="utf-8")
        for phrase in ("all three stages", "Do not add facts", "every substantive point"):
            self.assertIn(phrase, notes)

    def test_handoff_from_working_backwards_skips_answered_questions(self):
        # SPEC-0071 AC-016: doc-coauthoring does not re-ask carried-over context.
        self.assertIn("working-backwards", self.skill)
        self.assertIn("do not ask them again", self.skill)


class HackmdRetirementTests(unittest.TestCase):
    def test_package_tests_and_readme_entries_are_gone(self):
        # AC-005
        tracked = subprocess.run(
            ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.splitlines()
        self.assertFalse([path for path in tracked if path.startswith("hackmd-note-writer/")])
        self.assertFalse([path for path in tracked if "test_hackmd_" in path])
        self.assertNotIn("hackmd-note-writer", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "specs/SPEC-0067-hackmd-note-writer-direct-install.md").is_file())


if __name__ == "__main__":
    unittest.main()
