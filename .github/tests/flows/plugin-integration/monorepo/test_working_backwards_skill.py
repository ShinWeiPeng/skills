"""SKILL.md contract for the working-backwards package (SPEC-0070 AC-001~003, 006, 008, 010~016; SPEC-0071 AC-007, AC-016; SPEC-0082 AC-001~003, AC-005, AC-006, AC-008, AC-010, AC-012; SPEC-0091 AC-001~005, AC-008~010, AC-012, AC-013, AC-015~019, AC-021, AC-022)."""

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

    def test_is_a_way_of_asking_with_ask_matt_spec_rules(self):
        # SPEC-0091 AC-001: only the way of asking differs from ask-matt; there
        # is no second kind of SPEC.
        intro = self._section("# Working Backwards", "## 規則")
        self.assertIn("只改變怎麼問", intro)
        self.assertIn("紀錄規則和 ask-matt 完全一樣", intro)
        self.assertIn("一份 SPEC 對應一個變更或一個決定", intro)
        self.assertNotIn("討論 SPEC", self.text)

    def test_reasks_only_the_question_the_user_cannot_judge(self):
        # SPEC-0091 AC-015: re-ask one question, derive the answer, get consent,
        # then return to the other skill's next question; nothing else starts.
        section = self._section("## 中途換方式問一題", "## 紀錄方式")
        self.assertIn("回覆的第一句先告訴使用者：這一題換個方式問", section)
        self.assertIn("使用者答得出來的事", section)
        self.assertIn("推出原題的答案，說明理由和對使用者的影響", section)
        self.assertIn("請使用者同意", section)
        self.assertIn("使用者同意後，把原題", section)
        self.assertIn("換一個角度再問", section)
        self.assertIn("不要求他回去選原本的專業選項", section)
        self.assertIn("寫進目前 SPEC 的 Discussion", section)
        self.assertIn("回到原本的技能，問它的下一題", section)
        self.assertIn("不另建 SPEC、不拆解、不走「流程」的 8 步，也不問交接", section)

    def test_reasking_is_triggered_by_not_knowing_or_by_name(self):
        # SPEC-0091 AC-016: both triggers are in the description, which is all
        # another skill sees, and in the body; an explanation is only that.
        description = re.search(r"(?m)^description: (.+)$", self.frontmatter).group(1)
        section = self._section("## 中途換方式問一題", "## 紀錄方式")
        for text in (description, section):
            for phrase in ("不會選", "看不懂", "明說要用 working-backwards 問這一題"):
                self.assertIn(phrase, text)
        self.assertIn("只換方式問這一題", description)
        self.assertIn("使用者只說「解釋一下」時，只用白話解釋原題", section)
        # Not understanding a question of this skill's own flow does not leave it.
        self.assertIn("別的技能問到一半，使用者對目前這一題說", section)
        self.assertIn("不離開流程", section)

    def test_reasking_handles_very_technical_questions(self):
        # SPEC-0091 AC-021: no invented question when the options make no visible
        # difference; say what a wrong guess costs, because the user cannot tell.
        section = self._section("## 中途換方式問一題", "## 紀錄方式")
        self.assertIn("沒有看得出來的差別", section)
        self.assertIn("自己決定", section)
        self.assertIn("不硬湊問題", section)
        self.assertIn("要花錢、有風險或之後很難改的除外", section)
        self.assertIn("猜錯會怎樣、之後能不能改", section)

    def test_asks_only_what_the_user_can_answer(self):
        # SPEC-0091 AC-017: the AI makes the professional choices, except those
        # that cost money, are risky or are hard to change later.
        rules = self._section("## 規則", "## 中途換方式問一題")
        self.assertIn("只問使用者答得出來的事", rules)
        self.assertIn("專業選擇由你先決定", rules)
        self.assertIn("要花錢、有風險，或之後很難改的選擇，當場單獨問", rules)
        self.assertIn("使用者表示自己懂、想自己選的部分，就直接問他", rules)
        self.assertIn("同一句說明它是什麼", rules)

    def test_professional_choices_are_confirmed_before_handoff(self):
        # SPEC-0091 AC-017, AC-019: one table, confirmed once, before the
        # handoff question; ask-matt gets a confirmed SPEC and does not re-ask.
        plan = self._section("### 7. 往回推的計畫", "### 8. 交接或結束")
        self.assertIn("替使用者做的專業選擇", plan)
        self.assertIn("有替使用者做專業選擇時，一樣列成第 8 步的表一起確認", plan)
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("| 選了什麼 | 為什麼 | 對使用者的影響 |", handoff)
        self.assertIn("請使用者一次確認，確認後才問交接", handoff)
        self.assertIn("先把不用等同組其他 SPEC 的那幾份的選擇列成一張表", handoff)
        self.assertIn(
            "交給 ask-matt、又不用等同組其他 SPEC 的那幾份先改為 `status: confirmed` 再交接",
            handoff,
        )
        self.assertIn("已確認的專業選擇不再重問", handoff)
        self.assertLess(handoff.index("| 選了什麼 |"), handoff.index("只有以下四個選項"))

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
        # SPEC-0082 AC-001, AC-002; SPEC-0091 AC-022: analyse the whole message
        # and earlier conversation; the user confirms what is in the list, the
        # AI decides the order and says why.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        for phrase in ("整段訊息", "同一主題的對話", "先後", "依賴", "確認"):
            self.assertIn(phrase, section)
        self.assertIn("確認後才", section)
        self.assertIn("只問使用者有沒有漏掉的、或不需要的", section)
        self.assertIn("先後與依賴由你決定並說明理由", section)
        self.assertNotIn("請使用者確認清單與順序", section)

    def test_features_of_one_product_are_separate_problems(self):
        # SPEC-0091 AC-020: a simulated discussion kept "one product, three
        # features" as a single problem in one SPEC.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("可以分開做、分開確認做好了沒的每一件事，各算一個問題", section)
        self.assertIn("同一個產品的幾個功能也要拆開", section)
        self.assertIn("**只有一個問題**（只有一件事，不能再分開做）", section)

    def test_confirmed_list_creates_a_spec_per_problem(self):
        # SPEC-0091 AC-003: created at once, each naming its siblings and what
        # it depends on; the SPEC of step 1 serves the first problem.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("立刻為每個問題各建立一份 SPEC（`status: working`）", section)
        self.assertIn("第 1 步已建立的 SPEC 給清單的第一個問題用", section)
        record = self._section("## 紀錄方式", "## 流程")
        self.assertIn("每份的 Problem 寫明同組其他 SPEC 的編號", record)
        self.assertIn("自己依賴哪幾份", record)

    def test_single_problem_states_understanding_and_asks_customer(self):
        # SPEC-0082 AC-005: no extra confirmation round for a single problem.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("我理解的問題是", section)
        self.assertIn("同一則回覆", section)
        self.assertIn("不另外多一輪確認", section)

    def test_each_problem_runs_customer_to_plan_in_order(self):
        # SPEC-0082 AC-003: one pass of steps 3-7 per problem, in order.
        flow = self._section("## 流程", "### 1. 選技能")
        self.assertIn("依排好的順序", flow)
        self.assertIn("各走一次第 3～7 步", flow)

    def test_one_product_is_asked_its_shared_questions_once(self):
        # SPEC-0091 AC-018: customer, headline and pain once per product, written
        # into every SPEC of it so that each can be handed off alone.
        flow = self._section("## 流程", "### 1. 選技能")
        self.assertIn("同一個產品或系統的幾個問題", flow)
        self.assertIn("第 3～5 步（客戶、標題、痛點）只問一次", flow)
        self.assertIn("寫進它們每一份 SPEC 的 Problem", flow)
        self.assertIn("只問自己不同的地方", flow)
        self.assertIn("只補問那個問題", flow)
        self.assertIn("其他問題仍各自從第 3 步問起", flow)

    def test_no_rule_for_reusing_customers_or_reentering_the_flow(self):
        # SPEC-0091 AC-005 (DEC-015, replaces SPEC-0082 AC-007 and AC-011).
        customer = self._section("### 3. 客戶", "### 4. 標題")
        self.assertNotIn("沿用", customer)
        self.assertNotIn("從第二個問題起", customer)
        handoff = self._section("### 8. 交接或結束")
        self.assertNotIn("使用者選「繼續用 working-backwards 討論」時", handoff)
        self.assertNotIn("重新排總計畫", handoff)

    def test_multiple_problems_hand_off_each_problems_own_context(self):
        # SPEC-0082 AC-010: each problem carries its own customer, headline and
        # success picture; "continue" asks which problem to return to.
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("自己的客戶、標題與成功樣貌", handoff)
        self.assertIn("同一個技能", handoff)
        self.assertIn("回到哪一個問題", handoff)
        self.assertIn("新增一個問題", handoff)

    def test_related_problem_joins_list_unrelated_is_new_topic(self):
        # SPEC-0082 AC-012: related problems join the list; unrelated ones go
        # back to step 1; when unsure, ask the user one question.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        for phrase in ("同一個產品或系統", "同一批客戶", "互相依賴"):
            self.assertIn(phrase, section)
        self.assertIn("回第 1 步", section)
        self.assertIn("判斷不出來時問使用者一題", section)

    def test_paused_specs_stay_working(self):
        # SPEC-0091 AC-005 (replaces SPEC-0082 AC-013): a paused problem has its
        # own SPEC, so it stays working and nothing moves to Out of Scope.
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("選「先停在這裡」的 SPEC 維持 working", handoff)
        self.assertNotIn("移出這份 SPEC", handoff)
        self.assertNotIn("Out of Scope", handoff)

    def test_no_shared_spec_sections_per_problem(self):
        # SPEC-0091 AC-005 (replaces SPEC-0082 Solution 16): no per-problem
        # sections, because problems no longer share a SPEC.
        section = self._section("## 紀錄方式", "## 流程")
        self.assertNotIn("問題 1", section)
        self.assertNotIn("各有自己的小節", self.body)

    def test_new_problem_mid_discussion_joins_list(self):
        # SPEC-0082 AC-008: insert by order/dependency, one-line notice, carry on.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("清單外的新問題", section)
        self.assertIn("先後與依賴插進清單", section)
        self.assertIn("已加入清單第 N 項", section)
        self.assertIn("繼續目前的問題", section)

    def test_new_problem_gets_its_own_spec(self):
        # SPEC-0091 AC-005: a related problem gets a SPEC at once and every
        # sibling's list is updated; an unrelated one leaves this SPEC working.
        section = self._section("### 2. 拆解", "### 3. 客戶")
        self.assertIn("立刻為它建立 SPEC", section)
        self.assertIn("更新同組每份 SPEC 的清單與依賴", section)
        self.assertIn("已加入清單第 N 項：SPEC-####", section)
        self.assertIn("目前的 SPEC 維持 working", section)
        self.assertIn("Pending Question", section)

    def test_each_problem_has_its_own_spec(self):
        # SPEC-0091 AC-002 (replaces SPEC-0082 AC-004): one SPEC per problem.
        section = self._section("## 紀錄方式", "## 流程")
        self.assertIn("拆出多個問題時，每個問題各一份 SPEC", section)
        self.assertNotIn("全部記在同一份 SPEC", self.text)
        self.assertNotIn("記錄在同一份 SPEC", self.text)
        self.assertIn("每個問題各記錄在自己的 SPEC", self.frontmatter)
        self.assertIn("**每個答案都寫進目前這個問題的 SPEC**", self.body)
        readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
        self.assertIn("每個問題記在", readme)
        self.assertNotIn("同一份 SPEC", readme)
        self.assertNotIn("recorded in one SPEC", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_multiple_problems_merge_plans_and_hand_off_once(self):
        # SPEC-0082 AC-006: one merged plan, one handoff, per-problem destination.
        plan = self._section("### 7. 往回推的計畫", "### 8. 交接或結束")
        self.assertIn("總計畫", plan)
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("只問一次", handoff)
        self.assertIn("逐一標明", handoff)

    def test_overall_plan_gives_each_spec_its_place(self):
        # SPEC-0091 AC-004: ask once after everything is discussed, show the
        # ordered plan, and write each SPEC's place and prerequisites in it.
        plan = self._section("### 7. 往回推的計畫", "### 8. 交接或結束")
        self.assertIn("在每份 SPEC 的 Solution 寫明自己排第幾、要等哪幾份先完成", plan)
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("全部問題走完後只問一次", handoff)
        self.assertIn("在回覆列出排好順序的總計畫", handoff)
        self.assertIn("逐一標明每份 SPEC 交給誰", handoff)

    def test_only_specs_that_need_not_wait_are_handed_off(self):
        # SPEC-0091 AC-008: the others stay working with their destination and
        # prerequisites; rarer cases have no fixed question (DEC-015).
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("只先交接不用等同組其他 SPEC 的那幾份", handoff)
        self.assertIn("其中交給同一個技能的幾份一起交過去", handoff)
        self.assertIn("還要等同組其他 SPEC 的那幾份先不交接，狀態維持 working", handoff)
        self.assertIn("在 Solution 記下使用者選的去處與要等哪幾份", handoff)
        self.assertIn("直接交接，不再問去處", handoff)
        self.assertNotIn("繼續等，還是拿掉這個依賴", handoff)

    def test_waiting_specs_are_listed_with_how_to_resume(self):
        # SPEC-0091 AC-012
        handoff = self._section("### 8. 交接或結束")
        self.assertIn("列出還在等的 SPEC、各自在等誰", handoff)
        self.assertIn("前面完成後說「繼續 SPEC-####」", handoff)

    def test_settled_specs_are_not_edited(self):
        # SPEC-0091 AC-013
        record = self._section("## 紀錄方式", "## 流程")
        self.assertIn("已經是 `confirmed` 或 `implemented` 的 SPEC 不再修改", record)
        self.assertIn("更新同組的清單、依賴與順序時跳過它們", record)

    def test_single_primary_customer(self):
        # AC-014
        self.assertIn("只能有一個主要客戶", self.body)
        self.assertIn("次要客戶", self.body)

    def test_record_via_spec_governance(self):
        # AC-006, AC-011
        self.assertIn("mattpocock-skills:spec-governance", self.body)
        self.assertIn("specs/", self.body)
        for section in ("Problem", "Discussion", "Pending Question", "Solution"):
            self.assertIn(section, self.body)
        self.assertIn("同一個問題繼續討論時延續同一份 SPEC", self.body)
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

    def test_handoff_has_exactly_four_options(self):
        # SPEC-0091 AC-009: no invented options; doing it yourself is a pause.
        handoff = self._section("### 8. 交接或結束")
        self.assertEqual(re.findall(r"(?m)^(\d+)\. \*\*", handoff), ["1", "2", "3", "4"])
        self.assertIn("只有以下四個選項，不自己增加", handoff)
        pause = re.search(r"(?m)^3\. (.+)$", handoff).group(1)
        self.assertIn("先停在這裡", pause)
        self.assertIn("想自己照計畫做時也選這個", pause)
        self.assertIn("SPEC 維持 working", pause)

    def test_can_conclude_not_to_do_it(self):
        # AC-016
        self.assertIn("決定不做", self.body)
        self.assertIn("維持 working", self.body)

    def test_conclusion_without_handoff_is_settled_at_once(self):
        # SPEC-0091 confirmed item 7: only handoffs wait for the other problems.
        plan = self._section("### 7. 往回推的計畫", "### 8. 交接或結束")
        self.assertIn("結論是不做", plan)
        self.assertIn("不需要改程式碼或 repo、也不需要寫文件", plan)
        self.assertIn("談完這個問題就請使用者確認並定稿", plan)
        self.assertIn("不等其他問題", plan)
        self.assertIn("改為 `status: confirmed`", plan)
        # The rule is written once, so a single problem is not confirmed twice.
        self.assertEqual(self.body.count("也不需要寫文件時"), 1)

    def test_missing_spec_governance_stops(self):
        # AC-012
        self.assertIn("mattpocock-skills", self.body)
        self.assertIn("不改用其他格式或位置", self.body)


if __name__ == "__main__":
    unittest.main()
