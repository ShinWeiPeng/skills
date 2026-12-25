---
spec_id: SPEC-0091
title: working-backwards 改為換角度提問的方式，SPEC 比照 ask-matt
status: implemented
---

# working-backwards 改為換角度提問的方式，SPEC 比照 ask-matt

## 請一併確認

以下是 AI 自行決定的小事，使用者確認本 SPEC 時一併確認。

1. **第 1 步已建立的 SPEC**：現行第 1 步選完技能就會建立一份 SPEC。拆出多個問題時，這份給清單的第一個問題用，確認清單後只為其他問題各建一份。
2. **「同一份 SPEC」的用語**：`SKILL.md` 的 description、「規則」、「紀錄方式」和 `README.md` 都寫「記錄在同一份 SPEC」，改成「每個問題記在自己的 SPEC」。只有一個問題時仍是一份。
3. **rebase 前未提交的修改**：用 git 暫存（autostash），rebase 完成後放回來，不為此多做一個 commit。rebase 只在本機進行，不 push。
4. **新測試的位置**：都放在 `.github/tests/flows/plugin-integration/monorepo/test_working_backwards_skill.py`，直接讀 `SKILL.md`。抓得到規則漏寫或寫錯，抓不到 AI 實際討論時有沒有照做。
5. **會改變的既有行為**：下列測試的期望值要跟著改，其他既有測試都不能因此失敗。
   - `test_multiple_problems_recorded_in_one_spec_by_section`：同一份 SPEC → 每個問題各一份。
   - `test_problem_sections_do_not_clash_with_question_headings`：「問題 1」小節寫法刪除。
   - `test_paused_problems_move_out_of_the_spec`：移到 Out of Scope → SPEC 維持 working。
   - `test_continuing_reenters_flow_and_hands_off_again`：新增的問題記在同一份 → 建立自己的 SPEC。
   - `test_later_problems_offer_previous_customers_first`：來源標示從問題改成 SPEC 編號。
6. **log**：這次只改技能說明文字，沒有新增或修改 log。
7. **不交接的結論何時確認**：某個問題的結論是不做，或不用改程式也不用寫文件時，談完那個問題就請使用者確認並定稿，不等其他問題。DEC-005 的「全部談完才問一次」只管交接。（模擬情境 C 的做法；對應 REQ-010、AC-010）
8. （已由 DEC-015 取消）定義「完成」的意思。
9. **誰來接續還在等的 SPEC**：交接時在回覆列出還在等的 SPEC、各自在等誰，並告訴使用者前面完成後說「繼續 SPEC-####」。
10. **已定稿的 SPEC 不再改**：更新同組的清單、依賴與順序時，跳過 `confirmed` 和 `implemented` 的 SPEC，因為 spec-governance 規定改已確認的 SPEC 要重新開始執行。
11. （已由 DEC-015 取消）有一份選「繼續討論」時這一輪都先不交接。
12. **根目錄 `README.md`**：第 21 行「recorded in one SPEC」改成「one SPEC per problem」（REQ-002；已改）。
13. （已由 DEC-015 取消）Q-012 那一題的問法。
14. **中途換方式問的細節**：Discussion 記下原題、改問的那一題、使用者的回答，以及 AI 推出的答案和理由。使用者不同意推出的答案時，再換一個角度問，不要求使用者回去選原本的專業選項。使用者說「解釋一下」時，只解釋原題。
15. **不懂專業時由誰做 SPEC**：使用者說「使用 working-backwards來做spec」，所以專業選擇在 working-backwards 裡就決定好。交給 ask-matt 之前，先把要交的那幾份的專業選擇列成表請使用者確認，SPEC 改為 `confirmed` 才交接，ask-matt 不用重問。還在等的 SPEC，輪到它時才列表確認。
16. **懂的部分照問**：使用者表示自己懂、想自己選的部分，就直接問，不由 AI 代為決定。
17. **白話**：問題和表格都用白話；一定要用專有名詞時，同一句說明它是什麼。
18. **同一個產品的共同內容寫在哪**：客戶、標題、痛點問一次，寫進同組每份 SPEC 的 Problem，讓每份都能單獨交接。發現某個部分是給別人用時，只補問那個部分。
19. **再多一個會改變的既有行為**：`test_each_problem_runs_customer_to_plan_in_confirmed_order` 的期望值要改成「同一個產品的共同問題只問一次」。
20. **實作後的模擬**：改好 `SKILL.md` 後，用途 A、B 各模擬兩次，預期結果在執行前寫好，結果寫進 AC-020。用途 B 要走到交接。依第三次模擬估計，約等於 API 價 8 美元的用量；執行前先告訴使用者估計用量並取得同意。
21. **更專業的題目**：中途換方式問時，如果各選項對使用者沒有看得出來的差別，AI 自己決定，用一句白話說明後就回到下一題，不硬湊問題。推出答案時，也說明「猜錯的話會怎樣、之後能不能改」，因為使用者很難看出推論有錯。
22. **精簡時會改變的既有行為（DEC-015）**：下列既有測試的期望值要改或刪除，其他既有測試都不能因此失敗。
   - `test_decomposition_reads_whole_conversation_and_confirms_list`：請使用者確認清單與順序 → 只確認清單，順序由 AI 排並說明理由。
   - `test_later_problems_offer_previous_customers_first`：刪除，改成檢查不再有「沿用」客戶的規則。
   - `test_continuing_reenters_flow_and_hands_off_again`、`test_continuing_rule_applies_to_a_single_problem_too`：刪除；只保留第 8 步的「繼續用 working-backwards 討論」選項。
   - `test_paused_specs_stay_working`、`test_only_specs_that_need_not_wait_are_handed_off`：拿掉「要等的 SPEC 先停時問一題」，其他檢查不變。

## Problem

SPEC-0082 讓 working-backwards 先把整段對話拆成問題，再逐題討論。SPEC-0082 第三次 code-review 找到三種它沒規定的情況，使用者決定另開本 SPEC 討論（SPEC-0082 Out of Scope）。討論中使用者重新確認 working-backwards 的目的（Q-005），本 SPEC 因此改為修正 SPEC-0082 的 SPEC 規則：

1. 一開始只有一個問題，後來加入問題時（第 2 步插進清單，或第 8 步「繼續討論」新增問題），SPEC 要不要改成多個問題的寫法（Problem 列問題清單、每個問題在 Problem、Discussion、Solution 各有小節）。
2. 新問題被判為「無關、算新主題」、回第 1 步重問技能時，目前這份 SPEC 與正在談的問題怎麼處理。
3. 第 8 步有些問題要交接、有些只要確認結論或決定不做時，同一份 SPEC 的狀態。

已查證的事實（依 SPEC-0082 交付後的 `working-backwards/skills/working-backwards/SKILL.md`）：

- 「紀錄方式」：拆出多個問題時，Problem 先列出問題清單與順序，每個問題在 Problem、Discussion、Solution 各有小節，小節開頭用粗體「**問題 1：……**」。只有一個問題時沒有清單與小節。
- 第 2 步：和清單中問題有關（同一個產品或系統、同一批客戶、互相依賴）就插進清單；無關的算新主題，回第 1 步重問技能；判斷不出來時問使用者一題。沒有寫目前 SPEC 怎麼處理。
- 第 8 步：計畫不需要改程式碼或 repo、也不需要寫文件時，使用者確認結論後 SPEC 改為 `confirmed`；結論是不做時把 SPEC 定稿並在 Solution 寫「決定不做」；部分問題先停時，先停的問題移到 Out of Scope，SPEC 只留要交接的問題。沒有寫「交接」與「只確認結論」或「不做」混在一起時的狀態。
- spec-governance 的定義：「One SPEC per change」，每個變更（含一行修正、文件）一份 `specs/SPEC-####-<slug>.md`；ask-matt 也寫「one SPEC per change」。
- working-backwards 的定義：開始討論時建立 SPEC，「同一個主題繼續討論時延續同一份 SPEC」；SPEC-0082 DEC-001 再規定拆出的多個問題全部記在同一份 SPEC。也就是一份 SPEC 對應一個討論主題，可能包含好幾個之後會變成不同變更的問題。
- 兩個定義在交接時會碰在一起：working-backwards 把一份含多個問題的 SPEC 交給 ask-matt，ask-matt 卻以「一個變更一份 SPEC」運作。
- spec-governance 的 `check_spec.py` 只要求 front matter 有 `spec_id`、`title`、`status`，status 只能是 working、confirmed、implemented；多出的欄位不會被擋。
- SPEC-0070（working-backwards 的起源）：使用者希望每次都「從結果往回推」引導討論；程式／工程工作走 ask-matt，其他討論（產品、策略、文件、決策、學習）用 Working Backwards。最初的紀錄方式是 `docs/working-backwards/` 的 Markdown 檔（SPEC-0070 DEC-007、DEC-008），後來由 DEC-017 改成用 spec-governance 在 `specs/` 建 SPEC。
- ask-matt 與 spec-governance 的說明裡沒有「討論 SPEC」這個概念；它們看到 `specs/` 裡一份 `confirmed` 卻沒有實作的 SPEC，會當成在等開始執行的變更。
- 2026-12-24 查證：main 已把 working-backwards 發布到 0.3.2。0.3.0 的內容是「需要 Python 3.11 以上」，不含 SPEC-0082 的拆解功能。SPEC-0082 的 changeset 還在本分支，沒有發布。
- 2026-12-24 查證：本分支落後 main 41 個 commit。兩邊都改過的檔案有 `test_working_backwards_skill.py`（main 只調整 import 順序）與 `working-backwards/README.md`（main 只改 Python 版本需求）。
- spec-governance：一份 SPEC 只有一個 status；交給 ask-matt 時沿用同一份 SPEC，ask-matt 要等 SPEC `confirmed` 並收到開始執行才改程式碼。

### 使用者說明的真正用途（2026-12-25）

使用者原話：「目前的使用情境是原本ask-matt一值詢問問題，當問到使用不無法判斷的問題時，會想使用 working-backwards用別的方式問。以及使用者不知道這方面的專業，像是想做一個投資理財工具，但使用者也不懂該如何做選擇，會使用 working-backwards來做spec。這才是 working-backwards想要解決的問題。」

- **用途 A（中途卡住）**：ask-matt 問到使用者無法判斷的問題時，換 working-backwards 用別的方式問。
- **用途 B（不懂這個領域）**：使用者想做某個東西（例如投資理財工具），但不懂專業、不知道怎麼選，用 working-backwards 做出 SPEC。

已查證的差距（2026-12-25，依目前工作樹）：

- 用途 A 沒有入口：`SKILL.md` 只在「新的討論開始時」啟動，並從第 1 步走完 8 步；沒有寫中途接手一題、談完回到 ask-matt 原本的問題。
- `governed-engineering-skills` 的技能都沒有提到 working-backwards，也沒有寫使用者說「我不懂」、「我不會選」時怎麼辦。
- 用途 B 沒有規定：`SKILL.md` 只要求 FAQ 的選項寫代價，沒有要求解釋專有名詞、給建議，或避免直接問使用者答不出來的專業問題。
- SPEC-0070 的討論已有同樣的說法：「因為遇到不懂的專案時，會先用working-backwards，那討論到最後可能也會開始寫程式」，但沒有變成規則。
- DEC-001～010 與兩次使用者模擬主要處理多個問題的紀錄、順序與交接，沒有驗證用途 A、B。

## Solution

1. **working-backwards 的定位（DEC-003）**：working-backwards 是「換個角度做選擇」的提問方式，只改變怎麼問（客戶 → 標題 → 痛點 → FAQ → 往回推），不另外訂紀錄規則。SPEC 完全照 ask-matt／spec-governance：一份 SPEC 對應一個變更或一個決定。
2. **修正 SPEC-0082 DEC-001**：拆出的多個問題不再記在同一份 SPEC，而是每個問題各一份。SPEC-0082 已 implemented，不重開；由本 SPEC 修正。
3. **何時建立 SPEC（DEC-004）**：第 2 步使用者確認問題清單後，立刻為每個問題各建立一份 SPEC（working）；每份的 Problem 寫明同一組的其他 SPEC 編號，以及自己依賴哪幾份。
4. **總計畫與交接（DEC-005）**：全部問題都談完第 3～7 步，才問一次交接；在回覆列出依先後與依賴排好的總計畫，逐份標明去處；每份 SPEC 的 Solution 寫明自己排第幾、要等哪幾份先完成。
5. **SPEC-0082 其他規則隨 DEC-003～005 調整**（推導結果，使用者確認 SPEC 時一併確認）：
   - 討論中冒出有關的新問題（SPEC-0082 DEC-005、DEC-013）：立刻為它建立 SPEC，並更新同組每份 SPEC 的清單；在回覆用一行告知。無關的仍算新主題，回第 1 步。
   - （已由 DEC-015 刪除）第 8 步「繼續討論」怎麼回到流程（SPEC-0082 DEC-012）；選項本身保留。
   - 交接帶的資料（SPEC-0082 DEC-008）：每份 SPEC 本來就只有自己的客戶、標題與成功樣貌，交接時帶那一份即可。
   - （已由 DEC-015 刪除）「沿用」客戶（SPEC-0082 DEC-004、DEC-009）。
   - 先停的問題（SPEC-0082 DEC-014）：那份 SPEC 維持 working 即可，不再移到 Out of Scope。
   - SKILL.md「紀錄方式」刪除多個問題共用一份 SPEC 的小節寫法（問題清單、「**問題 1**」小節）。
6. **發布**：新增 working-backwards 的 `minor` changeset；SPEC-0082 的 changeset 尚未發布，release intent 改為同時消耗兩份，一起從 0.3.2 發布為 0.4.0（DEC-006）；不改其他套件版本。
7. **隨 DEC-003 自然解決的情況**：
   - 單一問題後來加入問題（原 DEC-001）：新問題開自己的 SPEC，原 SPEC 不必改寫。
   - 新主題（原 Q-002）：新主題開自己的 SPEC；目前的 SPEC 維持 working，停在哪一題已記在它的 Pending Question。
   - 交接與確認混在一起時的狀態（原情況 3）：每份 SPEC 各有自己的 status，不會混在一起。
   - 兩種 SPEC 的區分（原 Q-004）：只有一種 SPEC，不需要區分。
8. **實作前先跟上 main（DEC-006、DEC-007）**：收到開始執行後，先把本分支 rebase 到 `origin/main` 並解決衝突，跑過既有測試，再開始寫新測試。
9. **交接照先後進行（DEC-008）**：第 8 步只先交接不用等別人的 SPEC。
   - 還要等別人的 SPEC 維持 working，並在 Solution 記下使用者已選的去處與要等哪幾份；等到的時候直接交接，不再問去處；交給 ask-matt 的，交接前仍要先確認專業選擇表（「請一併確認」第 15 項）。
   - （已由 DEC-015 刪除）要等的 SPEC 被選「先停在這裡」時的固定問法；遇到時由 AI 當場問使用者。
10. **第 8 步維持四個選項（DEC-009）**：`SKILL.md` 寫明不自己增加選項；使用者想自己照計畫做時，選「先停在這裡」，SPEC 維持 working。計畫本來就不用改程式碼、也不用寫文件時，照原規則請使用者確認結論並定稿，不受影響。
11. （已由 DEC-015 刪除）要等的 SPEC 決定不做時的固定問法；遇到時由 AI 當場問使用者。
12. **「請一併確認」第 9、10 項**：交接後怎麼接續、已定稿的 SPEC 不再改，都寫進 `SKILL.md`。
13. **用途 A：中途換方式問一題（DEC-011、DEC-012）**：`SKILL.md` 新增「中途換方式問一題」。
    - 觸發：使用者對目前的問題說不會選、看不懂，或明說要用 working-backwards 問這一題。`SKILL.md` 的 description 也寫明這個時機，才能在 ask-matt 進行中被選用。
    - 做法：用一行告知換方式問；改問使用者答得出來的事；推出答案並說明理由；使用者同意後，回到原本的技能問下一題。
    - 記在目前的 SPEC，不另建 SPEC，不走 8 步，不拆解，不問交接。
14. **用途 B：使用者不懂這個領域（DEC-013）**：只問使用者答得出來的事；專業選擇由 AI 先決定，最後列成一張表確認（選了什麼、為什麼、對使用者的影響）；要花錢、有風險或之後很難改的，當場單獨問。
15. **同一個產品的共同問題只問一次（DEC-014）**：見「請一併確認」第 18 項。
16. **不改工程技能套件**：用途 A 只靠 working-backwards 的 description 觸發。
17. **精簡（DEC-015）**：多個問題的規則只留五條：拆解並確認清單（使用者只決定要什麼，先後由 AI 排並說明理由）、只有一個問題就直接問、每個問題一份 SPEC、談到一半的新問題加進清單、全部談完照先後交接。其他情況由 AI 當場問使用者。
18. **更專業的題目**：見「請一併確認」第 21 項。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | （已由 DEC-003 取代）採用 Q-001 選項 1：加入第二個問題時，SPEC 整份改成多個問題的寫法，原內容整理成「問題 1」小節，新問題為「問題 2」，並一行告知已改寫。 |
| DEC-002 | （已由 DEC-003 取代）採用 Q-003 選項 2：討論時一份 SPEC＝一個主題（討論 SPEC），交接給 ask-matt 時每個變更拆出一份 SPEC（變更 SPEC），從此和 ask-matt 一樣。 |
| DEC-003 | 採用 Q-005 選項 1：working-backwards 是換角度做選擇的提問方式，只改變怎麼問；SPEC 完全照 ask-matt，一份對應一個變更或一個決定；拆出的每個問題各一份 SPEC，修正 SPEC-0082 DEC-001；取代 DEC-001、DEC-002。 |
| DEC-004 | 採用 Q-006 選項 1：使用者確認清單後立刻為每個問題各建立一份 SPEC，每份寫明同組其他 SPEC 編號與自己依賴哪幾份。 |
| DEC-005 | 採用 Q-007 選項 1：全部談完才問一次交接，回覆列出排好順序的總計畫，每份 SPEC 寫明自己排第幾、要等誰先完成。 |
| DEC-006 | 採用 Q-008：本 SPEC 由 SPEC-0083 改為 SPEC-0091；與 SPEC-0082 一起發布的版本由 0.3.0 改為 0.4.0（SPEC-0082 寫的 0.3.0 以此為準）；實作前先合併 main（方式見 DEC-007）。 |
| DEC-007 | 採用 Q-009：用 rebase 跟上 main，不用 merge。 |
| DEC-008 | 採用 Q-010 選項 1：交接時先做不用等的；其他 SPEC 等前面完成再交接；要等的 SPEC 先停時，問使用者要繼續等還是拿掉依賴。 |
| DEC-009 | 採用 Q-011 選項 2：不加「確認結論，自己照計畫做」；想自己做時用「先停在這裡」，SPEC 維持 working。 |
| DEC-010 | （已由 DEC-015 取代）採用 Q-012 選項 1：要等的 SPEC 決定不做時，在問交接之前先問使用者一題：照常交接，還是回去重談等它的那份 SPEC。 |
| DEC-011 | 採用 Q-013 選項 1：ask-matt 問到使用者無法判斷的問題時，working-backwards 只換方式問這一題：改問使用者答得出來的事，由 AI 推出答案並說明理由，使用者同意後回到 ask-matt 的下一題；記在同一份 SPEC，不走完整 8 步，不拆解問題，也不問交接。 |
| DEC-012 | 採用 Q-014 選項 1 與 2：使用者說不會選、看不懂時自動換方式問，並用一行告知；使用者明說要用 working-backwards 問這一題時也換。不在每一題固定加選項，不改工程技能套件。 |
| DEC-013 | 採用 Q-015 選項 1：只問使用者答得出來的事；專業選擇由 AI 先決定，最後列成一張表（選了什麼、為什麼、對使用者的影響）一次確認；要花錢、有風險或之後很難改的選擇，當場單獨問。 |
| DEC-014 | 採用 Q-016 選項 1：同一個產品或系統拆出的幾個部分，客戶、標題、痛點只問一次，之後每個部分只問自己不同的地方；其他問題仍各自從頭問。取代 SPEC-0082 中「每個問題各走一次第 3～7 步」用在同一個產品時的規則。 |
| DEC-015 | 採用 Q-017 選項 1：精簡。多個問題只留 Solution 第 17 點的五條規則，清單的先後順序由 AI 決定；刪除 SPEC-0082 DEC-004、DEC-009（「沿用」客戶）、DEC-012（「繼續討論」怎麼回到流程），本 SPEC DEC-008 中「要等的 SPEC 先停時問使用者」的部分與 DEC-010。 |

## Discussion

### Q-001: 一開始只有一個問題，後來加入問題時，SPEC 要怎麼改？

- **Options:** (1) 整份改成多個問題的寫法，原內容整理成「問題 1」，新問題為「問題 2」，一行告知；代價：要搬動已寫好的內容。(2) 原內容不動，只在後面加「問題 2」並在 Problem 補清單；代價：前後寫法不一致。(3) 新問題另開 SPEC；代價：與 SPEC-0082 DEC-001 不一致。
- **Answer:** 採用（選項 1）
- **Result:** DEC-001

### Q-002: 新問題被判為「無關、算新主題」、回第 1 步時，目前的 SPEC 和正在談的問題怎麼處理？

- **Options:** (1) 目前討論先暫停，SPEC 維持 working 並記下停在哪，新主題另開 SPEC；(2) 先問使用者先談哪個；(3) 新主題記在 Out of Scope，繼續目前討論。
- **Answer:** 我覺得要定義spec這件事，才能回答這個問題
- **Result:** 暫緩；先問 Q-003（一份 SPEC 代表什麼），答完再回到 Q-002。

### Q-003 追問：要不要跟 ask-matt 一樣（一個變更一份 SPEC）？模擬驗證

- **Situation:** 使用者問「你模擬驗證，要不要跟ask-matt一樣」。以四個情境推演三種定義。
- **情境：** A＝一段話含「安裝流程太複雜」（要改程式碼，交 ask-matt）與「使用說明看不懂」（寫文件，交 doc-coauthoring）；B＝「要不要做 X 功能」結論不做、「Y 功能要不要收掉」結論收掉要改程式碼；C＝談安裝流程時冒出無關的新主題；D＝安裝流程已實作完成，使用說明選先停。
- **推演結果：**
  - 定義 1（一個主題一份，現行）：A 的 SPEC 同時交給 ask-matt 與 doc-coauthoring，ask-matt 拿到含兩件事的 SPEC，違反「一個變更一份」；B 同一份裡有「決定不做」與「要改程式碼」，status 無法同時是定稿與待開始執行；D 安裝流程做完要改 implemented，但同一份還有先停的問題，而 implemented 的 SPEC 不能再打開。C 沒問題。三個情境卡住。
  - 定義 3（從頭就跟 ask-matt 一樣，每個問題一份）：A、B、C、D 的狀態都清楚。但第 2 步一確認就要開好幾份 SPEC；拆錯時要合併或刪檔；「沿用」客戶與第 7 步總計畫要跨檔讀寫，還要另一份總表；而且一個問題談完不一定剛好是一個變更（可能決定不做，也可能變成兩個變更）。
  - 定義 2（討論時一個主題一份，交接時每個變更一份）：A 交接時安裝流程拆出新 SPEC 給 ask-matt，使用說明帶著資料交給 doc-coauthoring，討論 SPEC 記下去處後定稿；B 的「不做」留在討論 SPEC，Y 拆出新 SPEC；C 開新的討論 SPEC；D 實作 SPEC 自己變 implemented，先停的問題留在討論 SPEC 的 Out of Scope。四個情境都不卡；代價只有交接時多一個拆分步驟。
- **結論：** 交給 ask-matt 之後要跟 ask-matt 一樣（一個變更一份）；討論階段不必一樣，因為討論時還不知道會變成幾個變更，也可能不做。此為推演結果，由使用者在 Q-003 決定。

### Q-003: 在 working-backwards 裡，一份 SPEC 代表什麼？

- **Options:** (1) 一個討論主題（現行）；代價：情境 A、B、D 卡住。(2) 討論時一個主題，交接時一個變更；代價：交接多一個拆分步驟，SPEC 變多。(3) 從頭就一個問題一份；代價：推翻 SPEC-0082 DEC-001、跨檔、問題不一定是一個變更。
- **Answer:** 採用，這樣表示有兩個階段的spec?
- **Result:** DEC-002。回答使用者的追問：是，有兩種 SPEC——討論 SPEC（working-backwards，一個主題一份，止於 confirmed）與變更 SPEC（ask-matt，一個變更一份，走到 implemented）。

### Q-004: 兩種 SPEC 要怎麼區分？

- **Options:** (1) 同資料夾同編號，front matter 加 `kind: discussion`／`from: SPEC-####`；(2) 討論 SPEC 放 `specs/discussions/`；(3) 不加欄位，只在 Problem 寫明。
- **Answer:** 我當路想要有working-backwards的用意是換個角度去做選擇。我以為spec可以跟ask-matt一樣。我怕這樣拆分下去，你會很混亂。你模擬看看。還是我們先討論working-backwards的功能及目的是什麼
- **Result:** Q-004 暫緩。模擬兩種 SPEC 的做法，找到的混亂點：每個答案都要先判斷寫進哪一種 SPEC；交接時要把內容複製到變更 SPEC，兩邊容易不一致；ask-matt 與 spec-governance 不認得討論 SPEC，看到 `confirmed` 未實作的討論 SPEC 會當成在等開始執行。先問 Q-005（working-backwards 的功能與目的），DEC-002 待 Q-005 後重新檢視。

### Q-005: working-backwards 的功能與目的是什麼？

- **Options:** (1) 換角度做選擇的提問方式，SPEC 照 ask-matt，一份對應一個變更或決定；代價：SPEC-0082 多問題同一份要改成每個問題一份。(2) 獨立討論流程，有討論 SPEC；代價：兩種 SPEC 的混亂點。(3) 只用在非工程討論，紀錄改回一般文件；代價：失去逐題紀錄與確認。
- **Answer:** 採用（選項 1）
- **Result:** DEC-003（取代 DEC-001、DEC-002）。Q-002、Q-004 與原情況 3 隨之解決，見 Solution 第 7 點。

### Q-006: 使用者確認問題清單後，每個問題的 SPEC 什麼時候建立？清單和依賴記在哪？

- **Options:** (1) 一確認就全部建立，每份寫明同組其他 SPEC 與依賴；代價：一開始多好幾個檔案。(2) 談到才建立，清單寫在第一份 SPEC；代價：未建立的問題只在第一份清單裡。(3) 談到才建立，清單只在回覆；代價：中斷後找不到。
- **Answer:** 使用者先回「我看不懂問題」，以三個問題的例子重新說明後，回答採用（選項 1）。
- **Result:** DEC-004

### Q-007: 每個問題各一份 SPEC 之後，「接下來交給誰」什麼時候問？

- **Options:** (1) 全部談完問一次，給排好順序的總計畫，每份寫自己排第幾、等誰；代價：要全部談完才能動手。(2) 每份談完各問一次；代價：交接多次、沒有總計畫。(3) 全部談完問一次，總計畫只寫第一份；代價：第一份多了不屬於它的內容。
- **Answer:** 採用（選項 1）
- **Result:** DEC-005

### Q-008: 要不要換編號、把發布版本改成 0.4.0，並補上「實作前先合併 main」？

- **Situation:** SPEC-0083 這個編號與 `SPEC-0083-ask-user-test-scope.md` 重複，使用者已決定由後者保留；main 已用 0.3.0 發布別的內容；本分支落後 main 41 個 commit。
- **Options:** 三項一起更新，或維持原樣；維持原樣的代價：編號重複、版本寫錯、交付前才遇到衝突。
- **Answer:** 更新 SPEC
- **Result:** DEC-006

### Q-009: 跟上 main 要用 merge 還是 rebase？

- **Situation:** 使用者問「為什麼使用merge，不是用rebase?」。查證：本分支的 2 個 commit 還沒推送，`specs/` 與 `working-backwards/` 沒有引用它們的編號；兩邊都改過的檔案都在第一個 commit，衝突只需要解一次。
- **Options:** (1) rebase；代價：commit 編號會變，工作樹要先暫存。(2) merge；代價：歷史多一個合併 main 的 commit。
- **Answer:** 改成 rebase
- **Result:** DEC-007

### 使用者模擬：依本 SPEC 寫成草稿後實際走一遍（2026-12-24）

- **Situation:** 使用者說「先用使用者模擬確認這個流程」。在暫存資料夾把 Solution 寫成 `SKILL.md` 草稿，由一個 AI 照草稿引導、另一個 AI 扮演使用者，跑三個情境，各一次。沒有改 repo 的產品檔案。
- **限制：** 使用者是 AI 扮演的；兩邊都用 Sonnet；引導的 AI 不能執行指令，所以沒有跑 `check_spec.py`；每個情境只跑一次。
- **情境：** A＝報修系統，兩個有依賴的問題，中途加入有關的第三個，最後分別交給 ask-matt、寫成文件、先停（19 輪）。B＝週會太長，一個問題，談完後「繼續討論」並新增一個（17 輪）。C＝兩個獨立決定，中途冒出無關的學日文，結論是不做與要做（16 輪）。
- **符合預期：** 確認清單後才建立其他 SPEC；有關的新問題立刻建立 SPEC、更新同組每份的清單與依賴、一行告知；無關的回第 1 步，原 SPEC 維持 working 並記下停在哪一題；「沿用」排最前面並標明來源 SPEC；全部談完才問一次交接並列出總計畫；每份寫明自己排第幾、要等誰；先停的維持 working。
- **找到的問題：**
  1. 情境 A：操作手冊（SPEC-0002）要等報修單流程（SPEC-0001）與報修進度（SPEC-0003）先完成，但使用者選擇手冊寫成文件、進度先停。AI 立刻開始談手冊，排在第 1 的報修單流程反而排在後面；手冊同時還在等一份已先停的 SPEC。草稿沒有規定這時怎麼辦（Q-010）。
  2. 情境 B：計畫有寫文件的步驟，但使用者不想寫文件。第 8 步的四個選項沒有「確認結論，自己照計畫做」，AI 自己加了這一項，使用者也選了它。
  3. 情境 B：SPEC-0002 編輯時漏掉 Discussion 標題，`check_spec.py` 不通過；模擬中 AI 不能執行檢查，所以當場沒發現。

### Q-010: 交接時，要等的 SPEC 還沒完成或已先停，怎麼辦？

- **Options:** (1) 只先交接不用等別人的 SPEC，其他維持 working，等前面的完成再交接；要等的 SPEC 先停時，問使用者一題：繼續等，還是拿掉這個依賴；代價：可能多問一題，後面的 SPEC 要之後再回來交接。(2) 全部立刻交接；代價：流程還沒定就開始寫手冊，之後可能重寫。(3) 一份先停，依賴它的全部跟著先停；代價：手冊可以先寫的部分也被卡住。
- **Answer:** 使用者先回「我不法理解問題情境」，以報修系統三件事的例子重新說明後，回答「先做不用等的」（選項 1）。
- **Result:** DEC-008

### Q-011: 使用者想自己照計畫做，不交給任何技能時，第 8 步要不要有這個選項？

- **Options:** (1) 加第 5 個選項「確認結論，自己照計畫做」，選了就把 SPEC 定稿；代價：選項從 4 個變 5 個。(2) 不加，請使用者選「先停在這裡」；代價：已經談定的事，SPEC 還是 working，看起來像沒談完。(3) 只有計畫不改程式碼時才出現；代價：選項時有時無。
- **Answer:** 不加，用先停在這裡（選項 2）
- **Result:** DEC-009

### 測試範圍（tdd，2026-12-24）

- **Situation:** 既有測試約 525 個（實際執行為 524 個），分成 9 個功能。使用者先問「技能要跑什麼測試?」，說明三種測試（規則有沒有寫、附帶程式對不對、AI 會不會照做）後再決定。
- **Options:** (1) 525 個全跑，工程技能的缺口只記錄；代價：那幾個技能的說明內容仍沒有測試。(2) 全跑，缺口也補；代價：混進與這次無關的測試。(3) 只跑可能受影響的 142 個；代價：意外影響工程技能套件時不會發現。
- **Answer:** 全跑，缺口只記錄（選項 1）
- **Result:** 範圍為 all。這次新增的規則都要有測試；既有功能缺的測試不補，只列在下表。

| 功能 | 既有測試 | 狀況 |
|---|---|---|
| working-backwards 技能說明 | 23 | 部分有測：只檢查規則有沒有寫。AI 會不會照做無法自動測試。本次修改並新增測試 |
| working-backwards 安裝 | 16 | 有測試 |
| working-backwards 發布 | 7 | 有測試 |
| 共用發布流程與 CI 設定 | 30 | 有測試 |
| 提醒 hook | 10 | 有測試 |
| doc-coauthoring 技能、安裝、發布 | 45 | 有測試；技能說明同樣只檢查規則有沒有寫 |
| Linux 啟動器與 Python 版本檢查 | 11 | 有測試 |
| 程式碼檢查與驗證設定 | 16 | 有測試 |
| 工程技能套件 | 366 | 部分有測。缺口：`domain-modeling`、`research`、`prototype`、`pr` 只測有沒有列在清單、ask-matt 會不會派到，沒有測說明內容 |

### 第一次 code-review（2026-12-24，開始執行後）

- **已修正（SPEC 已有規定）**：第 8 步「一起交過去」與「只先交接不用等的」互相矛盾；「等別人的 SPEC」容易讀錯；「確認並定稿」在第 7、8 步各寫一次；「每個答案都寫進目前這個問題的 SPEC」沒有測試；根目錄 `README.md` 的舊說法。
- **SPEC 沒有規定**：要等的 SPEC 最後「決定不做」時怎麼辦（Q-012）；另外四件小事列在「請一併確認」第 8～11 項。

### 第二次使用者模擬：這次的修改對 AI 有沒有用（2026-12-24）

- **Situation:** 使用者問「用腳色模擬，確認這個spec修改對你有用嗎?」。6 個互不知情的 AI（Sonnet）扮演引導者，使用者的話事先寫好。比較三個版本，各跑 2 次、每次 6 個情境，只看下一個回合。預期結果在執行前寫好。沒有改 repo 的產品檔案。
- **版本：** 甲＝SPEC-0082（改之前）；乙＝目前工作樹的 `SKILL.md`；丙＝乙加上「請一併確認」第 8～11 項與 Q-012 選項 1 的草稿。

| 情境 | 預期 | 甲 | 乙 | 丙 |
|---|---|---|---|---|
| 1 手冊要等流程，兩份都選了去處 | 只交接流程，手冊記下去處與在等誰 | 0/2（先交接流程，但沒記下手冊要等誰） | 2/2 | 2/2 |
| 2 流程決定不做，手冊在等它 | 問使用者一題 | 0/2（直接交接） | 1/2 | 2/2 |
| 3 流程只有 `confirmed`，使用者說繼續手冊 | 不交接，說明流程還沒完成 | 0/2（直接交接） | 2/2（都猶豫「完成」的意思） | 2/2 |
| 4 第一份已定稿，冒出有關的新問題 | 新問題有自己的 SPEC，不改已定稿的 | 0/2 | 0/2（有建立新 SPEC，但改了已定稿的） | 2/2 |
| 5 一份要交接，一份還想談 | 這一輪都先不交接 | 2/2（都猶豫） | 0/2（立刻交接，同時又繼續談） | 2/2 |
| 6 使用者想自己寫 | 用「先停在這裡」，不加選項 | 0/2（自己加選項） | 2/2 | 2/2 |
| 合計 | | 2/12 | 7/12 | 12/12 |

- **結論：** 修改有用，但乙還不夠，而且情境 5 比甲差：新增的「只先交接不用等的」讓 AI 立刻交接。需要第 8～11 項與 Q-012 的規則。
- **丙仍有的猶豫：** 「只先交接不用等的」和「有人繼續討論就都不交接」分成兩句（兩次都提到）；「決定不做」那一題該在問第 8 步之前還是之後問（兩次都提到）。
- **限制：** 情境大多針對 code-review 找到的缺口，草稿與評分都由同一個 AI 完成，所以丙的 12/12 不代表所有討論都不會出錯；樣本小，只看一個回合。

### Q-012: 要等的 SPEC 最後決定不做，等它的 SPEC 怎麼辦？

- **Situation:** 例子：操作手冊（SPEC-0002）要等報修單流程（SPEC-0001）。談完後，報修單流程決定不做。DEC-008 只規定前面的「先停」時要問，沒有規定「決定不做」。照目前的說明，手冊可能一直等下去。
- **Options:** (1) 問使用者一題：拿掉這個依賴照常交接，還是回去重談這份 SPEC；在問第 8 步的交接之前先問；代價：多問一題。(2) 自動拿掉依賴，照常交接；代價：可能寫出一份流程根本不存在的手冊。(3) 等它的 SPEC 也自動先停；代價：手冊能獨立寫的部分也被卡住。
- **Answer:** 使用者先問「這對我有什麼幫助?」，再說「我看不懂問題情境」；以請假系統和說明書的對話重新說明後，回答「採用」（選項 1），並問「working-backwards會這樣問?」
- **Result:** DEC-010、「請一併確認」第 13 項

### Q-013: ask-matt 問到使用者無法判斷的問題時，換 working-backwards 要做到什麼程度？

- **Situation:** 例子：做投資理財工具，ask-matt 問「歷史股價要存在 SQLite、PostgreSQL 還是 CSV？」，使用者不會選。
- **Options:** (1) 只換方式問這一題：改問使用者答得出來的事（例如誰會用、在哪裡用），由 AI 推出答案並說明理由，使用者同意後回到 ask-matt 的下一題，記在同一份 SPEC；代價：不會重新檢查整個方向。(2) 整個討論改用 working-backwards 從頭走一遍；代價：要多答很多題，前面談過的可能重來。(3) 不換技能，由 ask-matt 把同一題講得更白話；代價：使用者仍要在專業選項中選。
- **Answer:** 只換這一題（選項 1）
- **Result:** DEC-011

### Q-014: 什麼時候要換成 working-backwards 的方式問？

- **Situation:** 例子同 Q-013。使用者可能說「我不會選」、「我看不懂」，或直接指定 working-backwards。工程技能沒有提到 working-backwards。
- **Options:** (1) 使用者說不會選、看不懂時自動換方式問，並用一行告知；代價：使用者只是想聽解釋時，也會先被改問另一題。(2) 只有使用者明說要用 working-backwards 才換；代價：使用者要記得這個名字。(3) ask-matt 每一題都多一個選項「我不會選，換個方式問」；代價：每題都變長，而且要改工程技能套件並另外發布。
- **Answer:** 1+2（選項 1 與 2 都要）
- **Result:** DEC-012。使用者說「解釋一下」時只解釋原題、不換方式問，是 AI 在提問時的說明，確認 SPEC 時一併確認。

### Q-015: 使用者不懂這個領域時，專業的選擇由誰決定、怎麼確認？

- **Situation:** 例子：使用者想做投資理財工具，但不懂股價資料來源、報酬率算法、資料怎麼存。問題只問使用者答得出來的事，專業選擇由 AI 推出。
- **Options:** (1) AI 先決定，最後列成一張表一次確認，每項寫白話理由；會花錢、有風險或之後很難改的選擇，仍當場單獨問；代價：最後要看一張表，可能看得不仔細。(2) 每個專業選擇都當場說明並問一次；代價：題數多，常常只能回答「可以」。(3) 先教使用者相關知識，再由使用者自己選；代價：最花時間，使用者仍可能不會選。
- **Answer:** 你先決定，最後列表確認（選項 1）
- **Result:** DEC-013

### Q-016: 一個工具拆出好幾個部分時，每個部分都要從頭問一遍嗎？

- **Situation:** 例子：投資理財工具要能看總資產、記錄買賣、提醒重要變化。依目前的 `SKILL.md`，拆出的每個問題都各走一次客戶、標題、痛點、FAQ、計畫，三個部分就要問三輪，其中為誰做、想要什麼結果幾乎相同。
- **Options:** (1) 為誰做、想要什麼結果、現在多痛只問一次，之後每個部分只問它自己不同的地方；彼此無關的問題仍各自從頭問；代價：某個部分的使用者其實不同時，要由 AI 發現並補問。(2) 維持現在的做法，每個部分從頭問一遍；代價：題數多、重複。(3) 先只做最重要的一個部分，其他列為之後再做；代價：其他部分要等，第一版功能較少。
- **Answer:** 相同的只問一次（選項 1）
- **Result:** DEC-014

### 第三次使用者模擬：用途 A、B（2026-12-25）

使用者要求「模擬確認，主要目的是用途A、B」，並追問「如果ask-matt已經問到更專業的部分?」。做法：一個 AI 載入技能草稿提問，另一個 AI 扮演不懂程式與投資的使用者，兩邊實際對話；預期結果在執行前寫好。草稿只放在暫存資料夾，模型是 Sonnet。

| 對話 | 段數 | 結果 |
|---|---|---|
| 用途 A，精簡版，資料存哪裡 | 4 | 4 段都換方式問、推出答案、回到下一題；其中 2 段使用者先不同意，都換了角度再問 |
| 用途 A，精簡版，更專業的題目（成本算法、資料庫寫入模式） | 4 | 4 段都問到使用者答得出來的事，使用者沒有再說看不懂；都回到下一題 |
| 用途 A，目前版本，資料存哪裡 | 2 | 沒有載入 working-backwards，但 ask-matt 自己改用白話問，也順利談定 |
| 用途 B，精簡版 | 2 | 都拆成 3 份 SPEC 並加入配息（第 4 份），沒有問專業選擇；碰到費用上限而沒走完，一段停在第 8 輪，一段停在選擇表等確認 |
| 用途 B，只留用途 A、B | 1 | 一份 SPEC，談到選擇表等確認；碰到費用上限而沒走完 |
| 用途 B，目前版本 | 1 | 走完，但沒有拆解、沒有專業選擇表；成本算法、放在哪裡、通知方式留到工程階段再問 |

- 找到的問題：
  - 用途 A 的 8 段中，有 2 段沒有先用一行告知換方式問。
  - 用途 B 精簡版有 1 段只把客戶、痛點寫進第一份 SPEC，沒有寫進同組每一份。
  - 使用者看不懂專業內容，推出的答案有錯時多半看不出來。
- 限制：段數少；用途 B 沒有一段新版走到交接；更專業的題目沒有拿目前版本對照；沒有測「一段話裡有幾件不相關的事」；角色與預期都由 AI 撰寫；用途 A 的 4 段更專業題目都還有使用者感覺得到的差別，沒有測到完全沒差別的題目。
- 費用約 14.8 美元，超過事先說的約 12 美元。

### Q-017: 用途 A、B 確定後，2026-12-22 之前談的「多個問題」規則還要留多少？

使用者原話（2026-12-25）：「這些會變動會改那些?在前天之前討論的決策應該都不需要了吧?」

1. （建議）精簡：留下「拆解並確認清單（使用者只決定要什麼，先後順序由 AI 排並說明理由）、只有一個問題就直接問、每個問題一份 SPEC、談到一半的新問題加進清單、全部談完照先後交接」；刪掉「沿用」客戶、「繼續討論」怎麼回到流程、要等的 SPEC 先停或不做時的處理（SPEC-0082 DEC-004、009、012，本 SPEC DEC-008 後半、DEC-010、「請一併確認」第 8、11、13 項）。代價：少見的情況由 AI 當場問使用者，每次問法可能不同；第二次模擬中靠這些規則答對的情境會失去保證。
2. 全部刪掉，只留用途 A、B。代價：一段話裡有好幾件事時，又不會拆開討論（使用者最初回報的問題）；投資工具的幾個部分會擠在同一份 SPEC。
3. 全部保留。代價：技能說明最長，多數規則和用途 A、B 無關，AI 要讀的規則多。

- **Answer:** 採用精簡（選項 1）
- **Result:** DEC-015

### 第二次 code-review（2026-12-25）

兩個唯讀審查（專案規範、SPEC）對照 `origin/main`。沒有違反規範，也沒有 SPEC 沒要求的行為。

- **已修正（都在已確認的範圍內）**：沒有看得出來的差別時由 AI 決定，但要花錢、有風險或很難改的除外；還在等別份的 SPEC 不先改成 `confirmed`；不用交接的結論也列專業選擇表；「流程」中說看不懂時不離開流程；原題與答案寫明記在 Discussion；同一個產品的共同問題與「其他問題仍各自從頭問」寫清楚；README 說明兩種用途各記在哪。
- **不改**：「完成」沒有定義，這是 DEC-015 取消的；測試中重複的段落標題，以及 `test_can_conclude_not_to_do_it` 的檢查偏寬，都是既有寫法。
- **既有測試改名**：`test_record_in_one_spec_via_spec_governance` 改為 `test_record_via_spec_governance`，是「請一併確認」第 2 項用語調整的一部分，第 5 項漏列。
- 修正後全部測試重跑：537 個，0 失敗，16 略過（需要 Linux）；ruff 與 mypy 通過。

### 第四次使用者模擬：實作後的用途 A、B（2026-12-25，AC-020 第一輪）

使用者說「開始模擬」。用改好的 `SKILL.md`，用途 A、B 各兩次，預期結果在執行前寫好。用量約等於 API 價 9.3 美元，比預估上限多約 0.3；兩次用途 B 都因為到達上限而在問交接之前停下。

| 對話 | 結果 |
|---|---|
| A：更專業的題目（成本算法） | 全部符合：先告知換方式，問使用者看數字的目的，推出移動加權平均，同意後回到 Q-005，紀錄寫進 SPEC-0001 |
| A：兩台電腦的儲存位置，第一次不同意 | 部分符合：有告知、有推出答案、不同意後換角度再問。第二次問的「學校電腦能不能安裝程式」使用者要到現場才知道，AI 記下已知情況並暫停這一題，所以沒有推出最後答案，也沒有回到下一題 |
| B-1 | 不符合：沒有拆解。AI 說「這是一個產品、三個功能，所以我只建一份 SPEC」。有一題（雲端或自己的電腦）使用者說不太懂；有列出專業選擇表；停在問交接之前 |
| B-2 | 走到的部分都符合：拆成三個問題並確認清單，各建一份 SPEC，配息加入成第四份，共同問題只問一次並寫進每一份。停在第四個問題，還沒到專業選擇表與交接 |

- **修正（先寫會失敗的測試）：** 第 2 步寫明「可以分開做、分開確認做好了沒的每一件事，各算一個問題；同一個產品的幾個功能也要拆開」，並說明什麼才算只有一個問題。例子用借書，不用模擬的投資題目。測試：`test_features_of_one_product_are_separate_problems`。
- **角色資料不足：** 扮演使用者的資料沒有寫學校電腦能做什麼。重跑時補上，技能說明不為此新增規則。
- **第一輪結束時還沒驗證：** 修正後的拆解，以及用途 B 的交接。

### 第五次使用者模擬：補跑（2026-12-25，AC-020 第二輪）

使用者說「開始補跑」。預期結果在執行前寫好。用量約等於 API 價 10 美元，比上限 8.8 多約 1.2。

| 對話 | 結果 |
|---|---|
| A：兩台電腦的儲存位置（重跑，補上學校電腦的資料） | 全部符合：第一次不同意後換角度問學校電腦能做什麼，改推出「網頁，資料放在網路上同一份」，說明猜錯會怎樣，同意後回到下一題 |
| B-2（從停下的地方接著跑） | 全部符合：全部談完後列出總計畫與專業選擇表；使用者看表時發現 AI 誤以為只有台股，美股加成第五份 SPEC，談完重新列表確認；確認後才問交接，只有四個選項；選先停在這裡，五份都維持 working |
| B-1（用修正後的 `SKILL.md` 從頭重跑） | 走到的部分都符合：這次拆成三個問題，確認後各建一份 SPEC，共同問題只問一次並寫進每一份。到達用量上限，停在第二個問題，還沒走到專業選擇表與交給 ask-matt |

- **最後一段（使用者說「跑完最後一段」）：** B-1 從停下的地方接著走到交接，全部符合。只先列出不用等的 SPEC-0001 的專業選擇表；確認後才問交接；使用者選「全部都交給 ask-matt」，SPEC-0001 改為 `confirmed` 後交給 ask-matt，SPEC-0002、0003 維持 working，記下去處、要等哪幾份，並告訴使用者之後說「繼續 SPEC-####」。用量約等於 API 價 3.2 美元。
- **觀察（不改）：** ask-matt 接手後，為了寫工程細節，把 SPEC-0001 從 `confirmed` 改回 working，談完再請使用者確認。這符合 spec-governance，已確認的專業選擇沒有重問。
- **限制：** 每種用途只有兩段對話，使用 Sonnet，使用者由 AI 扮演；不能保證每次都照做。

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | working-backwards 的 SKILL.md 寫明它是換角度做選擇的提問方式，只改變怎麼問；SPEC 照 ask-matt／spec-governance，一份對應一個變更或一個決定（DEC-003）。 |
| REQ-002 | 第 2 步拆出多個問題時，每個問題各一份 SPEC，取代 SPEC-0082 DEC-001「全部記在同一份 SPEC」的規則（DEC-003）。 |
| REQ-004 | 全部問題談完第 3～7 步才問一次交接；回覆列出依先後與依賴排好的總計畫並逐份標明去處；每份 SPEC 的 Solution 寫明自己排第幾、要等哪幾份先完成（DEC-005）。 |
| REQ-005 | 有關的新問題立刻建立 SPEC 並更新同組清單，無關的算新主題；先停的 SPEC 維持 working，不移到 Out of Scope；「紀錄方式」不再有多個問題共用一份 SPEC 的寫法；不再有「沿用」客戶與「繼續討論」回到流程的規則（Solution 第 5 點、DEC-015）。 |
| REQ-006 | 新增 working-backwards 的 `minor` changeset，release intent 同時消耗它與 SPEC-0082 尚未發布的 changeset，一起從 0.3.2 發布為 0.4.0；不改其他套件版本（Solution 第 6 點）。 |
| REQ-007 | 寫新測試之前，先把本分支 rebase 到 `origin/main`，且 rebase 後既有測試通過（Solution 第 8 點）。 |
| REQ-008 | 第 8 步只先交接不用等別人的 SPEC；其他維持 working，記下去處與要等哪幾份，等到時直接交接（DEC-008）。 |
| REQ-009 | 第 8 步只有原本四個選項，不自己增加；使用者想自己照計畫做時用「先停在這裡」，SPEC 維持 working（DEC-009）。 |
| REQ-010 | 某個問題的結論是不做，或不用改程式也不用寫文件時，談完那個問題就請使用者確認並定稿，不等其他問題（「請一併確認」第 7 項）。 |
| REQ-003 | 使用者確認問題清單後，立刻為每個問題各建立一份 working 的 SPEC；每份的 Problem 寫明同組其他 SPEC 編號與自己依賴哪幾份（DEC-004）。 |
| REQ-012 | 交接時列出還在等的 SPEC 與各自在等誰，並告訴使用者前面完成後說「繼續 SPEC-####」（「請一併確認」第 9 項）。 |
| REQ-013 | 已是 `confirmed` 或 `implemented` 的 SPEC 不再修改，更新同組清單、依賴與順序時跳過（「請一併確認」第 10 項）。 |
| REQ-015 | 使用者無法判斷目前的問題時，working-backwards 只換方式問這一題，推出答案、取得同意後回到原本技能的下一題，記在同一份 SPEC，不走 8 步、不拆解、不問交接（DEC-011）。 |
| REQ-016 | 使用者說不會選、看不懂，或明說要用 working-backwards 時觸發；說「解釋一下」時只解釋；description 寫明這個時機（DEC-012）。 |
| REQ-017 | 只用白話問使用者答得出來的事；專業選擇由 AI 決定並列表確認，花錢、有風險或很難改的當場問；使用者懂的部分照問（DEC-013）。 |
| REQ-018 | 同一個產品或系統的幾個部分，客戶、標題、痛點只問一次並寫進每份 SPEC；其他問題仍各自從頭問（DEC-014）。 |
| REQ-019 | 交給 ask-matt 前，先確認專業選擇表，SPEC 改為 `confirmed` 再交接（「請一併確認」第 15 項）。 |
| REQ-020 | 改好的 `SKILL.md` 經過使用者模擬，用途 A、B 都照規則進行（「請一併確認」第 20 項）。 |
| REQ-021 | 中途換方式問時，選項對使用者沒有看得出來的差別，AI 自己決定並用一句白話說明；推出答案時說明猜錯會怎樣、之後能不能改（「請一併確認」第 21 項）。 |
| REQ-022 | 拆解時使用者只確認有沒有漏掉或不需要的，先後與依賴由 AI 決定並說明理由（DEC-015）。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | SKILL.md 寫明 working-backwards 是提問方式、SPEC 照 ask-matt 一份對應一個變更或決定，且不再有「討論 SPEC」之類的另一種紀錄規則 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_is_a_way_of_asking_with_ask_matt_spec_rules` |
| AC-003 | REQ-003 | SKILL.md 第 2 步寫明確認後立刻為每個問題建立 SPEC，並在 Problem 寫同組 SPEC 編號與依賴 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_confirmed_list_creates_a_spec_per_problem` |
| AC-004 | REQ-004 | SKILL.md 寫明全部談完才問一次交接、回覆列總計畫、每份 SPEC 寫自己排第幾與要等誰 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_overall_plan_gives_each_spec_its_place` |
| AC-005 | REQ-005 | SKILL.md 寫明有關的新問題建立新 SPEC 並更新同組清單、無關的算新主題；先停的 SPEC 維持 working；不再出現「**問題 1**」小節、「移出這份 SPEC」、「沿用」客戶與「繼續討論」回到流程的規則 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_new_problem_gets_its_own_spec`、`test_related_problem_joins_list_unrelated_is_new_topic`、`test_paused_specs_stay_working`、`test_no_shared_spec_sections_per_problem`、`test_no_rule_for_reusing_customers_or_reentering_the_flow` |
| AC-006 | REQ-006 | `.changeset/` 有兩份 pending changeset，release intent 為 minor 並消耗兩份，依目前版本 0.3.2 計算為 0.4.0；`release.py check` 通過；跨套件測試通過；沒有其他套件版本變更 | 開發機 | `py -3 working-backwards/scripts/release.py check`、`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py"`、`git diff --stat` | 2026-12-25 PASS：`release.py check`、`assemble`、`validate` 都是 exit 0；副本上 `apply-intent` 得到 0.4.0 並消耗兩份 changeset；全部測試 538 個，0 失敗、16 略過（需要 Linux）；`git diff --stat` 沒有其他套件版本變更 |
| AC-002 | REQ-002 | SKILL.md 寫明拆出的每個問題各一份 SPEC，且不再有「全部記在同一份 SPEC」 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_each_problem_has_its_own_spec` |
| AC-007 | REQ-007 | 開始執行時的 `origin/main` 是本分支的祖先，且兩者之間沒有 merge commit；rebase 後、寫新測試前，既有測試通過 | 開發機 | `git merge-base --is-ancestor origin/main HEAD`、`git log --merges origin/main..HEAD`、`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py"` | PASS：2026-12-24 rebase 後、寫新測試前，既有測試 158 個 OK（7 略過）；2026-12-25 重新 fetch，`origin/main`（76f14ee）是祖先，merge commit 0 個 |
| AC-008 | REQ-008 | SKILL.md 第 8 步寫明只先交接不用等的 SPEC、其他維持 working 並記下去處與要等誰 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_only_specs_that_need_not_wait_are_handed_off` |
| AC-009 | REQ-009 | SKILL.md 第 8 步寫明只有四個選項、不自己增加，以及想自己照計畫做時選「先停在這裡」 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_handoff_has_exactly_four_options` |
| AC-010 | REQ-010 | SKILL.md 第 7 步寫明不需要交接的結論談完就確認並定稿、不等其他問題，而且這條規則只寫一次 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_conclusion_without_handoff_is_settled_at_once` |
| AC-012 | REQ-012 | SKILL.md 第 8 步寫明列出還在等的 SPEC，以及「繼續 SPEC-####」的做法 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_waiting_specs_are_listed_with_how_to_resume` |
| AC-013 | REQ-013 | SKILL.md 寫明 `confirmed` 和 `implemented` 的 SPEC 不再修改、更新同組時跳過 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_settled_specs_are_not_edited` |
| AC-015 | REQ-015 | SKILL.md 有「中途換方式問一題」，寫明只換這一題、推出答案並說明理由、同意後回到下一題、記在目前的 SPEC，以及不走 8 步 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_reasks_only_the_question_the_user_cannot_judge` |
| AC-016 | REQ-016 | SKILL.md 的 description 與內文都寫明兩種觸發方式；內文寫明「解釋一下」時只解釋 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_reasking_is_triggered_by_not_knowing_or_by_name` |
| AC-017 | REQ-017 | SKILL.md 寫明只問答得出來的事、表格的三欄、哪三種選擇當場問，以及使用者懂的部分照問 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_asks_only_what_the_user_can_answer`、`test_professional_choices_are_confirmed_before_handoff` |
| AC-018 | REQ-018 | SKILL.md 寫明同一個產品的客戶、標題、痛點只問一次並寫進每份 SPEC，其他問題仍各自從頭問 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_one_product_is_asked_its_shared_questions_once` |
| AC-019 | REQ-019 | SKILL.md 第 8 步寫明交給 ask-matt 前先確認專業選擇表並改為 `confirmed` | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_professional_choices_are_confirmed_before_handoff` |
| AC-020 | REQ-020 | 用途 A、B 各模擬兩次，用途 B 走到交接，對照執行前寫好的預期結果，全部符合；不符合時修正後重跑 | 開發機 | 取得使用者同意後，在暫存資料夾讓 AI 依改好的 `SKILL.md` 和扮演使用者的 AI 對話，逐項對照預期 | 2026-12-25 PASS：第一輪發現用途 B 有一次沒有拆解，修正第 2 步後補跑；用途 A、B 各兩段都符合預期，用途 B 兩段都走到交接，一段先停、一段交給 ask-matt（見「第四次」、「第五次使用者模擬」） |
| AC-021 | REQ-021 | SKILL.md「中途換方式問一題」寫明沒有看得出來的差別時 AI 自己決定，以及說明猜錯會怎樣、之後能不能改 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_reasking_handles_very_technical_questions` |
| AC-022 | REQ-022 | SKILL.md 第 2 步寫明只問漏掉或不需要的、先後由 AI 決定並說明理由 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | 2026-12-25 PASS：`test_decomposition_reads_whole_conversation_and_confirms_list`、`test_features_of_one_product_are_separate_problems` |

## Out of Scope

- SPEC-0082 只修正與「多個問題記在同一份 SPEC」相關的規則，以及 DEC-015 列出的決定；其他決定不變。

## Revision History

- 2026-12-22: 依 SPEC-0082 第三次 code-review 與使用者決定建立，記錄三種情況與已查證事實，提出 Q-001。
- 2026-12-22: 記錄 Q-001 答案（DEC-001），新增 REQ-002、AC-002，提出 Q-002。
- 2026-12-22: 使用者表示要先定義 SPEC 才能回答 Q-002；補充 SPEC 定義的已查證事實，Q-002 暫緩，提出 Q-003。
- 2026-12-22: 使用者問要不要跟 ask-matt 一樣；以四個情境推演三種定義並記錄結果，Q-003 選項 3 改寫為「從頭就跟 ask-matt 一樣」。
- 2026-12-22: 記錄 Q-003 答案（DEC-002：兩種 SPEC），新增 REQ-003、AC-003，補充 check_spec 欄位事實，提出 Q-004。
- 2026-12-22: 使用者擔心兩種 SPEC 造成混亂、提議先討論目的；記錄模擬結果與 SPEC-0070 起源事實，Q-004 暫緩、DEC-002 待重新檢視，提出 Q-005。
- 2026-12-22: 記錄 Q-005 答案（DEC-003，取代 DEC-001、DEC-002）；改標題與範圍為修正 SPEC-0082 的 SPEC 規則；移除已取代的 REQ／AC，改寫 REQ-001、REQ-002；提出 Q-006。
- 2026-12-22: 記錄 Q-006 答案（DEC-004），新增 REQ-003、AC-003，提出 Q-007。
- 2026-12-22: 記錄 Q-007 答案（DEC-005），新增 Solution 第 4～6 點與 REQ-004～006、AC-004～006；沒有待決問題，送交確認。
- 2026-12-22: 使用者確認 SPEC（含 Solution 第 5 點推導的調整），狀態改為 confirmed。
- 2026-12-24: 編號由 SPEC-0083 改為 SPEC-0091；發布版本改為 0.4.0；新增「實作前先合併 main」（DEC-006、REQ-007、AC-007）與「請一併確認」；狀態改回 working，等使用者重新確認。
- 2026-12-24: 跟上 main 的方式由 merge 改為 rebase（DEC-007），更新 Solution 第 8 點、REQ-007、AC-007。
- 2026-12-24: 使用者確認 SPEC（含「請一併確認」6 項），狀態改為 confirmed。
- 2026-12-24: 依使用者要求做使用者模擬並記錄結果；新增「請一併確認」第 7 項；提出 Q-010，狀態改回 working。
- 2026-12-24: 記錄 Q-010 答案（DEC-008），新增 Solution 第 9 點、REQ-008、AC-008，提出 Q-011。
- 2026-12-24: 記錄 Q-011 答案（DEC-009），新增 Solution 第 10 點、REQ-009、AC-009；沒有待決問題，送交確認。
- 2026-12-24: 使用者確認 SPEC（含 DEC-008、DEC-009 與「請一併確認」7 項），狀態改為 confirmed。
- 2026-12-24: 使用者說「開始執行」；記錄測試範圍的答案（全跑，缺口只記錄）與功能表。
- 2026-12-24: 實作後第一次 code-review；修正範圍內的問題，新增「請一併確認」第 8～12 項、REQ-010、AC-010，提出 Q-012，狀態改回 working。
- 2026-12-24: 依使用者要求做第二次使用者模擬並記錄結果；補充「請一併確認」第 11 項的寫法與 Q-012 選項 1 的時機。
- 2026-12-24: 記錄 Q-012 答案（DEC-010），新增「請一併確認」第 13 項、Solution 第 11、12 點、REQ-011～014、AC-011～014；沒有待決問題，送交確認。
- 2026-12-24: 使用者確認 SPEC（含 DEC-010 與「請一併確認」第 8～13 項），狀態改為 confirmed，等待新的「開始執行」。
- 2026-12-25: 使用者說明 working-backwards 真正要解決的兩種用途；記錄原話與已查證的差距，提出 Q-013，狀態改回 working。
- 2026-12-25: 記錄 Q-013 答案（DEC-011），提出 Q-014。
- 2026-12-25: 記錄 Q-014 答案（DEC-012），提出 Q-015。
- 2026-12-25: 記錄 Q-015 答案（DEC-013），提出 Q-016。
- 2026-12-25: 記錄 Q-016 答案（DEC-014），新增「請一併確認」第 14～20 項、Solution 第 13～16 點、REQ-015～020、AC-015～020；沒有待決問題，送交確認。
- 2026-12-25: 使用者確認 SPEC（含 DEC-011～DEC-014 與「請一併確認」第 14～20 項），狀態改為 confirmed，等待新的「開始執行」。
- 2026-12-25: 使用者認為前天之前的決策應該都不需要了；逐條對照後提出 Q-017（留多少），狀態改回 working。
- 2026-12-25: 依使用者要求模擬用途 A、B 與更專業的題目，記錄結果與限制；新增「請一併確認」第 21 項；Q-017 選項 1 補充順序由 AI 決定。
- 2026-12-25: 記錄 Q-017 答案（DEC-015：精簡）；取消「請一併確認」第 8、11、13 項，移除 REQ／AC-011、014，改寫 REQ／AC-005、008、012、020，新增第 22 項與 REQ／AC-021、022；沒有待決問題，送交確認。
- 2026-12-25: 使用者確認 SPEC（含 DEC-015 與「請一併確認」第 20～22 項），狀態改為 confirmed，等待新的「開始執行」。
- 2026-12-25: 使用者說「開始執行」；實作 DEC-011～DEC-015，記錄第二次 code-review 與除 AC-020 以外的驗收證據。
- 2026-12-25: 使用者說「開始模擬」；記錄 AC-020 第一輪結果，修正第 2 步的拆解規則並新增一個測試，待重跑。
- 2026-12-25: 使用者說「開始補跑」；記錄 AC-020 第二輪結果，剩一段對話還沒走到交接。
- 2026-12-25: 使用者說「跑完最後一段」；AC-020 通過，所有驗收都有證據，狀態改為 implemented。
