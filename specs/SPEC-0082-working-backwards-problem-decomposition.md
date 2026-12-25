---
spec_id: SPEC-0082
title: working-backwards 先分析整段對話、拆開問題再討論
status: implemented
---

# working-backwards 先分析整段對話、拆開問題再討論

## Problem

使用者發現：working-backwards 討論問題時，不會先把一整段對話分析過、拆成幾個問題，再一個一個討論。

已查證的事實：

- `working-backwards/skills/working-backwards/SKILL.md` 的流程是：1 選技能 → 2 客戶 → 3 標題 → 4 痛點 → 5 FAQ → 6 往回推的計畫 → 7 交接或結束，並寫明「依照以下順序進行，不跳步」。
- 第 1 步選完 working-backwards 後，只寫「建立 SPEC 並記下題目，繼續下一步」，直接進入第 2 步問客戶。
- 整份 SKILL.md 沒有任何一步要求先讀完使用者整段訊息或先前對話、找出裡面有幾個問題、把它們拆開。
- 第 3 步規定「新聞稿只能有一個主要客戶」，流程預設整段討論只有一個題目；一段話裡有多個問題時，其他問題沒有去處，只會被併進同一份新聞稿或被略過。
- 同一套件的 `AGENTS.md`：流程只寫在 `skills/working-backwards/SKILL.md` 一處，用繁體中文；只支援 Claude Code；發布變更需要套件 changeset。
- 目前版本 `working-backwards@0.2.2`。
- 套件測試 `.github/tests/flows/plugin-integration/monorepo/test_working_backwards_skill.py` 用文字比對檢查 SKILL.md：步驟標題必須依序是「### 1. 選技能」到「### 7. 交接或結束」，並檢查各步驟的關鍵字。新增步驟後步驟編號會變，這個測試要一起更新。
- 先前 changeset：新增流程行為用 `minor`（0.2.0），只調整紀錄方式用 `patch`（0.2.2）。

## Solution

1. **新增「拆解」步驟（DEC-001）**：選完 working-backwards 後、問客戶之前，先讀完使用者整段訊息與先前對話，列出拆出的問題，以及它們的先後與依賴關係，請使用者確認清單與順序。
2. **逐題討論（DEC-001）**：確認後，每個問題依序各走一次「客戶 → 標題 → 痛點 → FAQ → 往回推的計畫」。
3. **同一份 SPEC（DEC-001）**：所有拆出的問題記在同一份 SPEC，各問題在 Problem、Discussion、Solution 有自己的小節。
4. **只拆出一個問題時（DEC-002）**：仍寫出「我理解的問題是……」，並在同一則回覆直接問第一題（客戶），不另外多一輪確認；使用者可直接指正。
5. **交接時機（DEC-003）**：拆出多個問題時，全部討論完才做第 7 步：把各問題的計畫依先後與依賴合成一份總計畫，只問一次交接；不同問題要交給不同技能時，在同一題裡逐一標明每個問題交給誰。
6. **客戶相同時（DEC-004、DEC-009）**：從第二個問題起照樣問客戶。前面各問題選過的客戶（含次要客戶）都列成「沿用」選項，排在最前面，每個標明來自哪個問題，例如「沿用：維護者（問題 1）」；仍可複選。
7. **中途出現新問題（DEC-005）**：依它和現有問題的先後、依賴插進清單，用一行告訴使用者「已加入清單第 N 項」，然後繼續目前的問題；使用者不同意可直接說。
8. **SKILL.md 的改法**：新增「### 2. 拆解」，原本的客戶到交接改為第 3～8 步；分析範圍是開啟這個主題的訊息，以及之前談同一主題的對話；在「流程」開頭說明多個問題時依確認的順序，每個問題各走一次第 3～7 步；「紀錄方式」補上多個問題的小節寫法，並在 Problem 開頭列出確認過的問題清單。
9. **測試**：更新 `test_working_backwards_skill.py` 的步驟順序檢查，並為 AC-001～008 加上對應檢查；AC-009 由發布檢查（`release.py check`）與跨套件測試驗證。
10. **審查後修正測試（DEC-007）**：`_section()` 也檢查終點標題存在；兩個手寫切段的舊測試改用 `_section()`；AC-007 的測試補檢查「第二個問題」。
11. **多個問題的交接內容（DEC-008）**：第 8 步交接時，每個問題帶它自己的客戶、標題與成功樣貌；交給同一個技能的幾個問題一起交過去，逐題標明各自的資料。選「繼續用 working-backwards 討論」時，請使用者指定回到哪一個問題，或新增一個問題。
12. **第二次審查後的範圍內修正**：changeset 與 release intent 的描述改成 DEC-008、DEC-009 的行為；AC-003、AC-004、AC-008 的測試加嚴；README 與 description 的開頭改為「先把整段對話拆成幾個問題」（只有一個問題時不另外確認，符合 DEC-002）；第 8 步多個問題的兩段說明合成一段。
13. **「繼續討論」之後回到流程（DEC-012，取代 DEC-011）**：第 8 步選「繼續用 working-backwards 討論」時，請使用者指定回到哪一個問題，或新增一個問題。回到既有問題時，從它需要的步驟續談（補問 FAQ 或重談計畫）；新增的問題插進清單，走完第 3～7 步，並記在同一份 SPEC。談完後重新合成總計畫，再回到第 8 步問一次交接。
14. **新問題與新主題的界線（DEC-013）**：討論中（含第 8 步「繼續討論」）出現清單外的問題時，和清單中的問題有關（同一個產品或系統、同一批客戶，或和現有問題互相依賴）就依 DEC-005 插進清單；無關的算新主題，回第 1 步重問技能；判斷不出來時問使用者一題。
15. **有問題選「先停在這裡」（DEC-014）**：第 8 步各問題去處不同時，選「先停在這裡」的問題移出這份 SPEC，記在 Out of Scope 並註明之後另開新討論；這份 SPEC 只留要交接的問題，照常交給對應技能。全部問題都選先停時，沿用原規則：SPEC 維持 working。
16. **實作細節**：SKILL.md「紀錄方式」裡每個問題小節的範例改用不和 Discussion 的「### Q-001」同層的寫法；changeset 與 release intent 改寫成包含 DEC-012～014 的行為。
17. **第三次審查後的範圍內修正**：「繼續討論」的規則移出「拆出多個問題時」，只有一個問題時也適用；選項 4 補上「重談計畫」；選項 3 與最後一段不再寫「先停一律維持 working」，改為只有一個問題或全部先停時才維持 working；先停的問題已談過的小節留在原處當參考（Q-013 選項 1 寫明的代價）；第 8 步多個問題的規則改成分點。
18. **發布（DEC-006）**：新增 `working-backwards` 的 `minor` changeset（0.2.2 → 0.3.0）；不改其他套件版本。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 採用 Q-001 選項 1：選完技能後加一步「拆解」，列出問題與先後、依賴，請使用者確認；每個問題各走一次客戶→FAQ→計畫，全部記在同一份 SPEC 的不同小節。 |
| DEC-002 | 採用 Q-002 選項 1：只拆出一個問題時，寫出「我理解的問題是……」並在同一則回覆直接問客戶。 |
| DEC-003 | 採用 Q-003 選項 1：全部問題討論完才合成總計畫、問一次交接；不同問題交給不同技能時在同一題逐一標明。 |
| DEC-004 | 採用 Q-004 選項 1：第二個問題起照樣問客戶，前面選過的客戶排第一個選項並標「沿用」。 |
| DEC-005 | 採用 Q-005 選項 1：中途出現的新問題依先後、依賴插進清單，一行告知「已加入清單第 N 項」，繼續目前問題。 |
| DEC-006 | 採用 Q-006 選項 1：發布 `minor`（0.2.2 → 0.3.0）。 |
| DEC-007 | 採用 Q-007 選項 1：依審查結果修測試、更正 SPEC 文字（步驟編號、`py -3`、Solution 第 8、9 點），並在本 SPEC 討論交接帶哪個問題的資料與「沿用」的歧義。 |
| DEC-008 | 採用 Q-008 選項 1：交接時每個問題帶自己的客戶、標題與成功樣貌，交給同一技能的問題一起交、逐題標明；「繼續討論」時請使用者指定回到哪個問題或新增問題。 |
| DEC-009 | 採用 Q-009 選項 1：前面各問題選過的客戶都列成「沿用」選項排在最前面，標明來自哪個問題，可複選；細化 DEC-004。 |
| DEC-010 | 回答 Q-010：重開 SPEC-0082，在本 SPEC 逐題討論第二次審查找到的三個缺口。 |
| DEC-011 | （已由 DEC-012 取代）採用 Q-011 選項 2：「繼續討論」只能補問 FAQ；要新增問題時另開新討論、建立新 SPEC；取代 DEC-008 中「選繼續討論時可新增一個問題」的部分，DEC-008 其餘內容不變。 |
| DEC-012 | 使用者看過兩個選項的差異說明後，改採 Q-011 選項 1：回到指定問題從需要的步驟續談，新增的問題插進清單、走第 3～7 步並記在同一份 SPEC，談完重新合成總計畫、再問一次交接；取代 DEC-011。 |
| DEC-013 | 採用 Q-012 選項 1：和清單中問題有關（同一產品或系統、同一批客戶、互相依賴）就插進清單；無關算新主題，回第 1 步重問技能；判斷不出來時問使用者一題。 |
| DEC-014 | 採用 Q-013 選項 1：選「先停在這裡」的問題移出這份 SPEC，記在 Out of Scope 並註明另開新討論；這份 SPEC 只留要交接的問題，照常交接。 |

## Discussion

### Q-001: 一段話裡有多個問題時，working-backwards 要怎麼處理？

- **Options:** (1) 選完技能後加一步「拆解」，列出問題與先後、依賴並請使用者確認，每個問題各跑一次客戶→FAQ→計畫，記在同一份 SPEC 的不同小節；代價：SKILL.md 多一步，SPEC 變長。(2) 加「拆解」，每個問題各開一份 SPEC；代價：SPEC 變多，要另記 SPEC 間的先後與依賴。(3) 加「拆解」，只跑一個主要問題，其他記成待辦；代價：其他問題要等。(4) 不加步驟，在 FAQ 逐一追問其他問題；代價：其他問題沒有自己的客戶與成功標準。
- **Answer:** 採用（選項 1）
- **Result:** DEC-001

### Q-002: 只拆出一個問題時，還要先列出來請使用者確認嗎？

- **Options:** (1) 列出「我理解的問題是…」，同一則回覆直接問客戶；代價：要靠使用者自己發現理解錯了。(2) 一律先請使用者確認才問客戶；代價：每次多一輪問答。(3) 不列，直接問客戶；代價：看不出 AI 的理解，錯了也不會被發現。
- **Answer:** 採用（選項 1）
- **Result:** DEC-002

### Q-003: 拆出多個問題時，什麼時候做第 7 步「交接或結束」？

- **Options:** (1) 全部討論完合成總計畫、問一次交接，不同去處在同一題逐一標明；代價：要等全部討論完才能動手。(2) 每個問題討論完各問一次；代價：SPEC 狀態混雜，討論常被打斷。(3) 全部討論完、每個問題各問一次；代價：結尾多好幾題，看不到合起來的先後。
- **Answer:** 採用（選項 1）
- **Result:** DEC-003

### Q-004: 拆出的問題客戶相同時，第二個問題起還要再問客戶嗎？

- **Options:** (1) 照樣問，前面選過的客戶排第一個並標「沿用」；代價：每題多一輪，但不會套錯。(2) 拆解時問一次、全部共用；代價：客戶不同的問題可能套錯。(3) 每題從頭問；代價：重複最多。
- **Answer:** 採用（選項 1）
- **Result:** DEC-004

### Q-005: 討論到一半，使用者又提到清單外的新問題時怎麼辦？

- **Options:** (1) 依先後、依賴插進清單，一行告知後繼續目前問題；代價：清單與討論時間可能變長。(2) 停下來問要加入、待辦或不處理；代價：每次多一輪，打斷討論。(3) 只記在 Out of Scope 留到下次；代價：這次不會討論到。
- **Answer:** 採用（選項 1）
- **Result:** DEC-005

### Q-006: 這次發布的版本要升哪一級？

- **Options:** (1) `minor`（0.3.0），和 0.2.0 新增流程行為一致；代價：版本號跳較多。(2) `patch`（0.2.3）；代價：不符慣例，看不出流程變了。(3) `major`（1.0.0）；代價：被當成不相容改版，但沒有移除任何步驟。
- **Answer:** 採用（選項 1）
- **Result:** DEC-006

### Q-007: code-review 的結果要怎麼處理？

- **Situation:** 開始執行後的 code-review 找到：測試的 `_section()` 沒檢查終點標題、兩個舊測試沒改用它、AC-007 測試少檢查「第二個問題」；SPEC 的 AC-001、AC-006 用舊步驟編號，驗收指令用 `python`（這台電腦是 Python 2.7）；Solution 第 8、9 點與實作用詞不符；多個問題交接時沒說帶哪個問題的資料（(c)2）；「沿用」在前面選了不同客戶時有歧義（(c)3）。
- **Options:** (1) 修測試、更正 SPEC 文字，並在本 SPEC 討論 (c)2、(c)3；代價：多兩輪問答，要重新確認與開始執行。(2) 修測試、更正文字，(c)2、(c)3 記到 Out of Scope；代價：可能帶錯資料或不知道沿用誰。(3) 只修測試，SPEC 不動；代價：SPEC 與實作對不上。
- **Answer:** 修測試並討論缺口
- **Result:** DEC-007

### Q-008: 拆出多個問題時，交接要帶哪些資料？選「繼續討論」時回到哪裡？

- **Options:** (1) 每個問題帶自己的客戶、標題與成功樣貌，交給同一技能的一起交、逐題標明；「繼續討論」時請使用者指定回到哪個問題或新增；代價：交接內容變長。(2) 只帶總計畫加第一個問題的資料，「繼續討論」回到最後一個問題；代價：其他問題要被重問。(3) 一次只交一個問題；代價：違反 DEC-003。
- **Answer:** 採用（選項 1）
- **Result:** DEC-008

### Q-009: 前面幾個問題選過不同的客戶（或一題選了好幾個）時，「沿用」要列哪些？

- **Options:** (1) 前面各問題選過的客戶都列成「沿用」選項排最前，標明來自哪個問題，可複選；代價：選項變多。(2) 只沿用上一個問題的主要客戶；代價：更早的客戶要重選。(3) 合成一個「沿用全部」；代價：可能帶入無關客戶。
- **Answer:** 採用（選項 1）
- **Result:** DEC-009

### Q-010: 第二次 code-review 找到的三個缺口怎麼處理？

- **Situation:** 缺口一：第 1 步「換了新主題」要重問技能，第 2 步「清單外的新問題」要插進清單，兩者界線沒寫。缺口二：第 8 步選「繼續討論」或新增問題後，要走哪些步驟、要不要重新合成總計畫並再問交接，沒寫。缺口三：不同問題去向不同（例如一個交給 ask-matt、一個先停）時，同一份 SPEC 的狀態沒規定。
- **Options:** (1) 重開 SPEC-0082，三個缺口各問一題；代價：多三輪問答，要重新確認與開始執行。(2) 先交付，缺口另開 SPEC-0091；代價：0.3.0 發布時這三種情況由 AI 自己判斷。(3) 不處理；代價：一直沒有規則。
- **Answer:** 重開 SPEC-0082
- **Result:** DEC-010

### Q-011: 第 8 步選「繼續用 working-backwards 討論」之後，要怎麼回到流程？

- **Options:** (1) 回到指定問題從需要的步驟續談，新增問題走第 3～7 步，再合成總計畫、再問交接；代價：交接可能問第二次。(2) 只能補問 FAQ，新增問題另開新討論、建新 SPEC；代價：新問題在另一份 SPEC，與 DEC-001 不一致。(3) 只更新該問題計畫，不重合成、不再問交接；代價：總計畫可能過時。
- **Answer:** 採用（選項 2）
- **Result:** DEC-011

### Q-011（重新說明後）: 「繼續討論」的兩個選項差在哪？

- **Situation:** 使用者回覆「我看不懂這兩個選項的差異」。說明：只補問既有問題時兩者相同；差在交接前才想到的新問題 C——選項 1 把 C 加進同一份 SPEC、和 A、B 合成總計畫一起交接；選項 2 讓 C 另開新討論與新 SPEC，A、B 先交接。
- **Options:** 維持選項 2（DEC-011）；改成選項 1。
- **Answer:** 改成選項 1
- **Result:** DEC-012（取代 DEC-011）

### Q-012: 討論中出現清單外的新問題時，什麼算「新問題」，什麼算「新主題」？

- **Options:** (1) 有關（同一產品或系統、同一批客戶、互相依賴）就插進清單，無關回第 1 步，判斷不出來問一題；代價：靠 AI 判斷，偶爾多一輪。(2) 一律插進清單，使用者明說才換主題；代價：無關問題混進同一份 SPEC。(3) 每次都先問使用者；代價：每次多一輪，推翻 DEC-005。
- **Answer:** 採用（選項 1）
- **Result:** DEC-013

### Q-013: 第 8 步各問題去處不同、其中有問題選「先停在這裡」時，SPEC 怎麼處理？

- **Options:** (1) 先停的問題移到 Out of Scope 並註明另開新討論，SPEC 只留要交接的問題；代價：先停的問題要重新開討論。(2) 留在同一份 SPEC 標「先停」；代價：確認時帶著沒談完的問題。(3) 有一個先停就整份先停；代價：可先做的也被卡住。
- **Answer:** 採用（選項 1）
- **Result:** DEC-014

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | working-backwards 在問客戶之前，先分析使用者整段訊息與先前對話，找出其中包含的問題。 |
| REQ-002 | 拆出問題後，列出問題清單與它們的先後、依賴關係，請使用者確認清單與順序，才開始討論第一個問題（DEC-001）。 |
| REQ-003 | 每個拆出的問題依確認的順序，各走一次客戶、標題、痛點、FAQ、往回推的計畫（DEC-001）。 |
| REQ-004 | 所有拆出的問題記在同一份 SPEC，每個問題在 Problem、Discussion、Solution 有自己的小節（DEC-001）。 |
| REQ-005 | 只拆出一個問題時，回覆先寫出「我理解的問題是……」，並在同一則回覆直接問客戶，不另外多一輪確認（DEC-002）。 |
| REQ-006 | 拆出多個問題時，全部問題討論完才做交接或結束：依先後與依賴把各問題的計畫合成一份總計畫寫進 Solution，只問一次交接；不同問題要交給不同技能時，在同一題逐一標明（DEC-003）。 |
| REQ-007 | 從第二個問題起照樣問客戶；前面各問題選過的客戶都列成「沿用」選項，排在最前面，每個標明來自哪個問題（例如「沿用：維護者（問題 1）」），仍可複選（DEC-004、DEC-009）。 |
| REQ-008 | 討論中出現清單外的新問題時，依先後、依賴插進清單，在回覆用一行告知「已加入清單第 N 項」，然後繼續目前的問題（DEC-005）。 |
| REQ-010 | 拆出多個問題時，第 8 步交接每個問題帶自己的客戶、標題與成功樣貌；交給同一技能的幾個問題一起交過去並逐題標明；選「繼續用 working-backwards 討論」時，請使用者指定回到哪一個問題或新增一個問題（DEC-008、DEC-012）。 |
| REQ-011 | 第 8 步選「繼續用 working-backwards 討論」後，回到既有問題時從它需要的步驟續談（補問 FAQ 或重談計畫）；新增的問題插進清單、走完第 3～7 步並記在同一份 SPEC；談完重新合成總計畫，再回到第 8 步問一次交接（DEC-012）。 |
| REQ-012 | 討論中（含第 8 步「繼續討論」）出現清單外的問題時：和清單中問題有關（同一產品或系統、同一批客戶、互相依賴）就插進清單；無關的算新主題，回第 1 步重問技能；判斷不出來時問使用者一題（DEC-013）。 |
| REQ-013 | 第 8 步各問題去處不同時，選「先停在這裡」的問題移出這份 SPEC，記在 Out of Scope 並註明之後另開新討論；這份 SPEC 只留要交接的問題，照常交給對應技能（DEC-014）。 |
| REQ-009 | 新增 `working-backwards` 的 `minor` changeset，發布為 0.3.0；不改其他套件版本（DEC-006）。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | SKILL.md 在第 3 步「客戶」之前有第 2 步「拆解」，要求分析整段訊息並列出拆出的問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_fixed_question_order_one_at_a_time`、`test_decomposition_reads_whole_conversation_and_confirms_list`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-002 | REQ-002 | SKILL.md 的拆解步驟要求列出先後與依賴，並在使用者確認後才進入第一個問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_decomposition_reads_whole_conversation_and_confirms_list`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-003 | REQ-003 | SKILL.md 寫明每個問題依序各走一次客戶到計畫的步驟 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_each_problem_runs_customer_to_plan_in_confirmed_order`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-004 | REQ-004 | SKILL.md 的「紀錄方式」寫明多個問題記在同一份 SPEC、各自的小節 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_multiple_problems_recorded_in_one_spec_by_section`、`test_problem_sections_do_not_clash_with_question_headings`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-005 | REQ-005 | SKILL.md 的拆解步驟寫明只有一個問題時，寫出理解並在同一則回覆問客戶 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_single_problem_states_understanding_and_asks_customer`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-006 | REQ-006 | SKILL.md 第 7、8 步寫明多個問題時先合成總計畫、只問一次交接，並可逐一標明各問題交給誰 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_multiple_problems_merge_plans_and_hand_off_once`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-007 | REQ-007 | SKILL.md 客戶步驟寫明第二個問題起，前面各問題選過的客戶都列成排在最前面的「沿用」選項，並標明來自哪個問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_later_problems_offer_previous_customers_first`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-008 | REQ-008 | SKILL.md 寫明中途出現的新問題插進清單並一行告知，繼續目前問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_new_problem_mid_discussion_joins_list`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-010 | REQ-010 | SKILL.md 第 8 步寫明每個問題帶自己的客戶、標題與成功樣貌，且「繼續討論」要請使用者指定回到哪一個問題或新增一個問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_multiple_problems_hand_off_each_problems_own_context`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-011 | REQ-011 | SKILL.md 第 8 步寫明「繼續討論」後新增的問題走第 3～7 步、記在同一份 SPEC，並在談完後重新合成總計畫、再問一次交接 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_continuing_reenters_flow_and_hands_off_again`、`test_continuing_rule_applies_to_a_single_problem_too`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-012 | REQ-012 | SKILL.md 寫明「有關」的三種情況、無關回第 1 步，以及判斷不出來時問使用者 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_related_problem_joins_list_unrelated_is_new_topic`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-013 | REQ-013 | SKILL.md 第 8 步寫明先停的問題移到 Out of Scope、註明另開新討論，SPEC 只留要交接的問題 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"` 新增對應檢查 | `test_paused_problems_move_out_of_the_spec`；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_working_backwards_skill.py"`：Ran 23, OK |
| AC-009 | REQ-009 | `working-backwards/.changeset/` 有一個 `minor` changeset，且沒有其他套件的版本變更；跨套件測試全部通過 | 開發機 | `py -3 working-backwards/scripts/release.py check`、`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py" -v` 與 `git diff --stat` | `.changeset/problem-decomposition.md` 為 `"working-backwards": minor`，`release-intent.json` bump minor；`release.py check`、`assemble`、`validate` 通過；`git diff --stat origin/main` 只改 working-backwards 與其測試；跨套件測試在 session 資料夾外的乾淨副本連跑兩次：Ran 121, OK (skipped=7)。在 session 資料夾內跑時，doc-coauthoring 與 working-backwards 安裝測試偶發 `[WinError 5] 存取被拒`，同一份內容在乾淨副本與 main 副本都通過，判斷為該資料夾的檔案鎖定，與本變更無關。 |

## Out of Scope

- 第三次 code-review 找到、本 SPEC 沒規定的三種情況，使用者決定另開 SPEC-0091 討論：(1) 一開始只有一個問題、後來加入問題時，SPEC 要不要改成多個問題的寫法；(2) 新問題被判為新主題、回第 1 步時，目前的 SPEC 與正在談的問題怎麼處理；(3) 有些問題要交接、有些只要確認結論或決定不做時，SPEC 的狀態。
- 不改 ask-matt、doc-coauthoring 與 discussion-picker-hook。

## Revision History

- 2026-12-22: 建立 SPEC，記錄問題與已查證事實，提出 Q-001。
- 2026-12-22: 記錄 Q-001 答案（DEC-001），新增 REQ-002～004，提出 Q-002。
- 2026-12-22: 記錄 Q-002 答案（DEC-002），新增 REQ-005，提出 Q-003。
- 2026-12-22: 記錄 Q-003 答案（DEC-003），新增 REQ-006，提出 Q-004。
- 2026-12-22: 記錄 Q-004 答案（DEC-004），新增 REQ-007，補充測試與 changeset 事實，提出 Q-005。
- 2026-12-22: 記錄 Q-005 答案（DEC-005），新增 REQ-008，提出 Q-006。
- 2026-12-22: 記錄 Q-006 答案（DEC-006），新增 REQ-009，補上 SKILL.md 改法與測試；沒有待決問題，送交確認。
- 2026-12-22: 使用者確認 SPEC，狀態改為 confirmed。
- 2026-12-22: code-review 後記錄 Q-007（DEC-007），狀態改回 working；更正 AC-001、AC-006 步驟編號與驗收指令（改用 `py -3`）、Solution 第 8、9 點；新增 Solution 第 10 點；提出 Q-008。
- 2026-12-22: 記錄 Q-008 答案（DEC-008），新增 REQ-010、AC-010，提出 Q-009。
- 2026-12-22: 記錄 Q-009 答案（DEC-009，細化 DEC-004），更新 REQ-007、AC-007；沒有待決問題，送交確認。
- 2026-12-22: 使用者再次確認 SPEC（含 DEC-007～009），狀態改為 confirmed。
- 2026-12-22: 第二次 code-review 後完成範圍內修正（Solution 第 12 點）；記錄 Q-010（DEC-010），狀態改回 working，提出 Q-011。
- 2026-12-22: 記錄 Q-011 答案（DEC-011，取代 DEC-008 部分內容），新增 REQ-011、AC-011，修改 REQ-010；提出 Q-012。
- 2026-12-22: 使用者看過說明後改採 Q-011 選項 1（DEC-012 取代 DEC-011），改寫 Solution 第 13 點、REQ-011、AC-011，REQ-010 恢復「或新增一個問題」；Q-012 仍待答。
- 2026-12-22: 記錄 Q-012 答案（DEC-013），新增 REQ-012、AC-012，提出 Q-013。
- 2026-12-22: 記錄 Q-013 答案（DEC-014），新增 REQ-013、AC-013、Solution 第 15、16 點；沒有待決問題，送交確認。
- 2026-12-22: 使用者第三次確認 SPEC（含 DEC-010～014），狀態改為 confirmed。
- 2026-12-22: 第三次 code-review 後完成範圍內修正（Solution 第 17 點）；三種未規定情況記入 Out of Scope 並另開 SPEC-0091；填入 AC-001～013 驗收證據，狀態改為 implemented。
- 2026-12-24: 只更新引用編號：另開的 SPEC 由 SPEC-0083 改為 SPEC-0091，內容不變。
