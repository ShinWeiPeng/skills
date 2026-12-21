"""SKILL.md contract for the working-backwards package (SPEC-0070 AC-001~003, 006, 008, 010~016; SPEC-0071 AC-007, AC-016)."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[5]
PACKAGE = ROOT / "working-backwards"
SKILL = PACKAGE / "skills/working-backwards/SKILL.md"


class WorkingBackwardsSkillTests(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", self.text, re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md requires YAML frontmatter")
        self.frontmatter, self.body = match.group(1), match.group(2)

    def test_package_is_standalone(self):
        # AC-003: the skill lives in its own package, not in the engineering bundle.
        self.assertTrue(SKILL.is_file())
        self.assertFalse(
            any(
                (ROOT / "governed-engineering-skills/skills").rglob(
                    "working-backwards/SKILL.md"
                )
            )
        )

    def test_identity_and_traditional_chinese(self):
        # AC-008: English name, Traditional Chinese description and body.
        self.assertRegex(self.frontmatter, r"(?m)^name: working-backwards$")
        description = re.search(r"(?m)^description: (.+)$", self.frontmatter).group(1)
        self.assertLessEqual(len(description), 1024)
        for text in (description, self.body):
            self.assertGreater(len(re.findall(r"[一-鿿]", text)), 20)
        self.assertIn("新聞稿", description)

    def test_fixed_question_order_one_at_a_time(self):
        # AC-001, AC-013: fixed step order, one question at a time.
        steps = [
            "### 1. 選技能",
            "### 2. 客戶",
            "### 3. 標題",
            "### 4. 痛點",
            "### 5. FAQ",
            "### 6. 往回推的計畫",
            "### 7. 交接或結束",
        ]
        positions = [self.body.find(step) for step in steps]
        self.assertNotIn(-1, positions, positions)
        self.assertEqual(positions, sorted(positions))
        self.assertIn("一次只問一題", self.body)
        self.assertIn("至少一題", self.body)

    def test_start_of_discussion_asks_which_skill(self):
        # AC-010; SPEC-0071 AC-007: a three-way choice at the start of a new discussion.
        section = self.body[self.body.find("### 1. 選技能") : self.body.find("### 2. 客戶")]
        self.assertIn("新的討論", section)
        for choice in ("**working-backwards**", "**ask-matt**", "**doc-coauthoring**"):
            self.assertIn(choice, section)
        self.assertIn("doc-coauthoring", self.frontmatter)

    def test_single_primary_customer(self):
        # AC-014
        self.assertIn("只能有一個主要客戶", self.body)
        self.assertIn("次要客戶", self.body)

    def test_record_in_one_spec_via_spec_governance(self):
        # AC-006, AC-011
        self.assertIn("mattpocock-skills:spec-governance", self.body)
        self.assertIn("specs/", self.body)
        for section in ("Problem", "Discussion", "Pending Question", "Solution"):
            self.assertIn(section, self.body)
        self.assertIn("同一份 SPEC", self.body)
        self.assertIn("簡短的事實問答", self.body)
        self.assertNotIn("docs/working-backwards", self.text)

    def test_engineering_goes_to_ask_matt_without_own_flow(self):
        # AC-002: delegate engineering; no second engineering workflow here.
        self.assertIn("mattpocock-skills:ask-matt", self.body)
        for forbidden in ("開始執行", "TDD", "red-green"):
            self.assertNotIn(forbidden, self.body)

    def test_handoff_lists_ask_matt_and_doc_coauthoring(self):
        # AC-015; SPEC-0071 AC-016: four choices, never automatic, context carried over.
        section = self.body[self.body.find("### 7. 交接或結束") :]
        for choice in ("交給 ask-matt", "交給 doc-coauthoring", "先停在這裡", "繼續用 working-backwards"):
            self.assertIn(choice, section)
        self.assertIn("不自動交接", section)
        for carried in ("讀者", "目的", "成功樣貌"):
            self.assertIn(carried, section)
        self.assertIn("不再重問", section)

    def test_can_conclude_not_to_do_it(self):
        # AC-016
        self.assertIn("決定不做", self.body)
        self.assertIn("維持 working", self.body)

    def test_missing_spec_governance_stops(self):
        # AC-012
        self.assertIn("mattpocock-skills", self.body)
        self.assertIn("不改用其他格式或位置", self.body)


if __name__ == "__main__":
    unittest.main()
