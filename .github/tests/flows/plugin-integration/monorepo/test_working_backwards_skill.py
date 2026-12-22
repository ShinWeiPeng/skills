"""SKILL.md contract for the working-backwards package (SPEC-0070 AC-001~003, 006, 008, 010~016; SPEC-0071 AC-007, AC-016; SPEC-0082 AC-001~008, AC-010~013)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PACKAGE = ROOT / "working-backwards"
SKILL = PACKAGE / "skills/working-backwards/SKILL.md"


class WorkingBackwardsSkillTests(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", self.text, re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md requires YAML frontmatter")
        self.frontmatter, self.body = match.group(1), match.group(2)

    def _section(self, start, end=None):
        begin = self.body.find(start)
        self.assertNotEqual(begin, -1, start)
        if end is None:
            return self.body[begin:]
        finish = self.body.find(end, begin)
        self.assertNotEqual(finish, -1, end)
        return self.body[begin:finish]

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
        # SPEC-0082 AC-001: 拆解 comes before 客戶.
        steps = [
            "### 1. 選技能",
            "### 2. 拆解",
            "### 3. 客戶",
            "### 4. 標題",
            "### 5. 痛點",
            "### 6. FAQ",
            "### 7. 往回推的計畫",
            "### 8. 交接或結束",
        ]
        positions = [self.body.find(step) for step in steps]
        self.assertNotIn(-1, positions, positions)
        self.assertEqual(positions, sorted(positions))
        self.assertIn("一次只問一題", self.body)
        self.assertIn("至少一題", self.body)

    def test_start_of_discussion_asks_which_skill(self):
        # AC-010; SPEC-0071 AC-007: a three-way choice at the start of a new discussion.
        section = self._section("### 1. 選技能", "### 2. 拆解")
        self.assertIn("新的討論", section)
        for choice in ("**working-backwards**", "**ask-matt**", "**doc-coauthoring**"):
            self.assertIn(choice, section)
        self.assertIn("doc-coauthoring", self.frontmatter)

    def test_decomposition_reads_whole_conversation_and_confirms_list(self):
        # SPEC-0082 AC-001, AC-002: analyse the whole message and earlier
        # conversation, list problems with order and dependencies, confirm first.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        for phrase in ("整段訊息", "同一主題的對話", "先後", "依賴", "確認"):
            self.assertIn(phrase, section)
        self.assertIn("確認後才", section)

    def test_single_problem_states_understanding_and_asks_customer(self):
        # SPEC-0082 AC-005: no extra confirmation round for a single problem.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("我理解的問題是", section)
        self.assertIn("同一則回覆", section)
        self.assertIn("不另外多一輪確認", section)

    def test_each_problem_runs_customer_to_plan_in_confirmed_order(self):
        # SPEC-0082 AC-003: one pass of steps 3-7 per problem, in order.
        flow = self._section("## 流程", "### 1. 選技能")
        self.assertIn("依確認的順序", flow)
        self.assertIn("各走一次第 3～7 步", flow)

    def test_later_problems_offer_previous_customers_first(self):
        # SPEC-0082 AC-007: from the second problem on, every earlier customer
        # is offered first as 沿用, labelled with the problem it came from.
        section = self._section("### 3. 客戶", "### 4. 標題")
        for phrase in ("第二個問題", "沿用", "最前面", "來自哪個問題", "複選"):
            self.assertIn(phrase, section)
        self.assertIn("沿用：維護者（問題 1）", section)

    def test_multiple_problems_hand_off_each_problems_own_context(self):
        # SPEC-0082 AC-010: each problem carries its own customer, headline and
        # success picture; "continue" asks which problem to return to.
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("自己的客戶、標題與成功樣貌", handoff)
        self.assertIn("同一個技能", handoff)
        self.assertIn("回到哪一個問題", handoff)
        self.assertIn("新增一個問題", handoff)

    def test_continuing_reenters_flow_and_hands_off_again(self):
        # SPEC-0082 AC-011: a new problem runs steps 3-7 in the same SPEC, then
        # the overall plan is merged again and the handoff is asked again.
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("新增的問題插進清單，走完第 3～7 步", handoff)
        self.assertIn("記在同一份 SPEC", handoff)
        self.assertIn("重新合成總計畫，再問一次交接", handoff)

    def test_related_problem_joins_list_unrelated_is_new_topic(self):
        # SPEC-0082 AC-012: related problems join the list; unrelated ones go
        # back to step 1; when unsure, ask the user one question.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        for phrase in ("同一個產品或系統", "同一批客戶", "互相依賴"):
            self.assertIn(phrase, section)
        self.assertIn("回第 1 步", section)
        self.assertIn("判斷不出來時問使用者一題", section)

    def test_paused_problems_move_out_of_the_spec(self):
        # SPEC-0082 AC-013: paused problems go to Out of Scope for a later
        # discussion; the SPEC keeps only the handed-off problems.
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("移出這份 SPEC", handoff)
        self.assertIn("Out of Scope", handoff)
        self.assertIn("另開新討論", handoff)
        self.assertIn("只留要交接的問題", handoff)
        # Discussed content stays as reference (the cost the user accepted).
        self.assertIn("已經談過的小節留在原處當參考", handoff)
        # Only when every problem pauses does the SPEC stay working; option 3
        # must not say so unconditionally.
        self.assertIn("全部問題都選先停時，SPEC 維持 working", handoff)
        self.assertNotIn("先停在這裡**：SPEC 維持 working", handoff)

    def test_continuing_rule_applies_to_a_single_problem_too(self):
        # SPEC-0082 AC-011: the re-entry rule is not limited to several problems.
        handoff = self._section("### 8. 交接或結束")
        start = handoff.find("使用者選「繼續用 working-backwards 討論」時")
        self.assertNotEqual(start, -1)
        paragraph_start = handoff.rfind("\n\n", 0, start) + 2
        self.assertFalse(handoff[paragraph_start:start].startswith("拆出多個問題時"))
        self.assertIn("補問 FAQ 或重談計畫", handoff)

    def test_problem_sections_do_not_clash_with_question_headings(self):
        # SPEC-0082 Solution 16: the per-problem example is not a level-3
        # heading, so it does not sit beside Discussion's "### Q-001".
        section = self._section("## 紀錄方式", "## 流程")
        self.assertNotIn("### 問題", section)
        self.assertIn("問題 1", section)

    def test_new_problem_mid_discussion_joins_list(self):
        # SPEC-0082 AC-008: insert by order/dependency, one-line notice, carry on.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("清單外的新問題", section)
        self.assertIn("先後與依賴插進清單", section)
        self.assertIn("已加入清單第 N 項", section)
        self.assertIn("繼續目前的問題", section)

    def test_multiple_problems_recorded_in_one_spec_by_section(self):
        # SPEC-0082 AC-004: one SPEC, a section per problem in Problem,
        # Discussion and Solution.
        section = self._section("## 紀錄方式", "## 流程")
        self.assertIn("拆出多個問題時，全部記在同一份 SPEC", section)
        self.assertIn("在 Problem、Discussion、Solution 各有自己的小節", section)

    def test_multiple_problems_merge_plans_and_hand_off_once(self):
        # SPEC-0082 AC-006: one merged plan, one handoff, per-problem destination.
        plan = self._section("### 7. 往回推的計畫", "### 8. 交接或結束")
        self.assertIn("總計畫", plan)
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("只問一次", handoff)
        self.assertIn("逐一標明", handoff)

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
        section = self._section("### 8. 交接或結束")
        for choice in (
            "交給 ask-matt",
            "交給 doc-coauthoring",
            "先停在這裡",
            "繼續用 working-backwards",
        ):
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
