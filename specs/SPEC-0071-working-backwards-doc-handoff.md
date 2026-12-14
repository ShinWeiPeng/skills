---
spec_version: 1
spec_id: SPEC-0071
revision: 32
status: confirmed
change_set: working-backwards-doc-handoff
working_id: WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff
task_ref: task-working-backwards-doc-handoff
branch_ref: main
---

# 寫文件時先用 working-backwards 討論，再交給 doc-coauthoring

## Problem

使用者希望寫文件也套用 working-backwards：先用 working-backwards 討論文件要怎麼寫，討論完再交給 doc-coauthoring 撰寫。使用者同時問：doc-coauthoring 是否還需要？是否要先把 working-backwards（SPEC-0070）做完？

已查證的事實：

- SPEC-0070（已實作，PR #68 合併，發布為 `working-backwards@0.1.0`）定義 working-backwards：每次新的討論先問使用者要用 ask-matt 還是 working-backwards；依序問客戶、標題、痛點、FAQ、往回推的計畫，再決定交接或結束；計畫出現改程式碼或 repo 的步驟時才問是否交給 ask-matt。SPEC-0070 沒有任何交給 doc-coauthoring 的路徑。
- `doc-coauthoring/skills/doc-coauthoring/SKILL.md` 分三個階段：Stage 1 Context Gathering（Initial Questions：文件類型、主要讀者、讀完後期望的影響、範本或格式、其他限制；之後收集資訊）、Stage 2 Refinement & Structure（釐清問題、腦力激盪、篩選、缺口檢查、逐段撰寫、反覆修改）、Stage 3 Reader Testing（用沒有上下文的子代理測試讀者會不會看懂）。
- doc-coauthoring Stage 1 的「主要讀者」「讀完後期望的影響」與 working-backwards 的「客戶」「標題（成功樣貌）」是同一類問題；Stage 2 的逐段撰寫與 Stage 3 的讀者測試，working-backwards 沒有對應步驟。
- doc-coauthoring 是本 repo 的獨立套件，有自己的 release 流程與 marketplace 外掛。
- doc-coauthoring 來自 Anthropic 上游技能（`doc-coauthoring/UPSTREAM.md` 固定上游 commit 與雜湊，寫明不另維護第二套流程）；本 repo 的版本已有在地修改紀錄。
- `hackmd-note-writer/skills/hackmd-note-writer/SKILL.md`：把現有對話或資料依主題重組成一份可直接貼入 HackMD 的 Markdown 筆記；不得補充來源沒有的技術事實；每個內容單元都要有去處（正文或保留附錄）；使用 HackMD 原生 `[TOC]`、`###### tags:`、MathJax，並驗證輸出；沒有讀者測試，基本上一次產出整份。
- hackmd-note-writer 套件內容：`hackmd-note-writer/`（README、package.json、安裝程式與三個啟動檔、技能）、測試 `.github/tests/flows/plugin-integration/monorepo/test_hackmd_install.py` 與 `test_hackmd_desktop.py`、`.github/validation/layout.yaml` 與 `architecture/manifest.yaml` 的登記、根 `README.md` 的目錄樹與章節。它沒有 release 流程，遠端沒有它的版本標籤或發布分支，也沒有安裝在這台電腦。SPEC-0067 記錄它的直接安裝設計。
- 工程路由規則 `engineering-risk-routing/references/routing-rules.json` 用 `hackmd`、`整理成筆記` 等詞把筆記類請求排除在工程路由外；這條規則不依賴 hackmd-note-writer 套件存在。
- governed-engineering-skills 的安裝啟動檔（`scripts/install-marketplace.ps1` 等）可替 Codex、Claude 或兩者安裝外掛；使用者也可以不經啟動檔，直接在 Claude Code 裡安裝外掛，這時不會執行任何安裝程式。
- SPEC-0070 DEC-005：working-backwards 只支援 Claude Code，hook 只寫入 Claude Code 的 `~/.claude/settings.json`。
- working-backwards SKILL.md 第 7 步「交接或結束」目前只在計畫出現改程式碼或 repo 的步驟時，問使用者交給 ask-matt、先停在這裡或繼續討論；沒有交給 doc-coauthoring 的選項；不自動交接（SPEC-0070 DEC-018）。
- working-backwards 與 doc-coauthoring 的安裝程式下載的是整個 repo 在該版本標籤（例如 `working-backwards@0.1.0`）的 zip，裡面包含 repo 內所有套件；governed-engineering-skills 的啟動檔從使用者已取得的 repo 內執行。因此安裝當下，同一份內容裡就有 discussion-picker-hook 的安裝程式（前提是它已在該版本標籤之前合併）。
- 安裝方式有兩種：(1) 套件的安裝程式（啟動檔或 `scripts/install.py`），會執行 REQ-009 的 hook 檢查；(2) 直接用 Claude Code 的外掛指令（`claude plugin install` 或 `/plugin install`）從 repo 的 marketplace 安裝，不會執行任何安裝程式，因此不檢查 hook。`.claude-plugin/marketplace.json` 目前列出 `mattpocock-skills`（governed-engineering-skills）與 `doc-coauthoring`，這兩個可用方式 (2) 安裝；working-backwards 不在 marketplace，只能用安裝程式。使用者表示會用安裝程式安裝（DISC-018）。
- doc-coauthoring 與 hackmd-note-writer 都沒有 hook，只靠模型依技能描述自行判斷；這台電腦目前只有使用者個人的 ask-matt `UserPromptSubmit` hook，working-backwards 尚未安裝。

## Solution

1. **合併（DEC-002）**：HackMD 筆記的寫法併入 doc-coauthoring，成為它的輸出方式；不再使用 hackmd-note-writer 寫文件。
2. **預設格式（DEC-002）**：使用者沒有提供範例文件時，一律以 Markdown 語法呈現；有範例文件時依範例格式。
3. **HackMD 語法（DEC-003）**：預設產出一般 Markdown；使用者說要貼到 HackMD 時，才加上 `[TOC]`、`###### tags:` 等 HackMD 專用語法。
4. **移除套件（DEC-004）**：從 repo 移除 hackmd-note-writer 套件及其測試、驗證登記與 README 說明；SPEC-0067 保留為歷史紀錄。
5. **整理既有討論（DEC-005）**：「整理以上討論」或「整理成筆記」也走 doc-coauthoring 完整三階段（收集背景、逐段撰寫、讀者測試），不另設捷徑模式；整理時不補來源沒有的事實，每個重點都要有去處。
6. **入口三選一（DEC-006）**：新討論開始時，hook 提醒改成問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring；使用者一開始就說要寫文件時，可直接進 doc-coauthoring，不必先經過 working-backwards。取代 REQ-001 的「寫文件先用 working-backwards」。
7. **獨立的 hook 套件（DEC-007）**：只有一個 hook，提醒「工程請求先用 ask-matt」與「新討論先問三選一」，由新的獨立小套件安裝與移除；working-backwards 與 doc-coauthoring 的安裝程式本身不再寫 hook。
8. **安裝完成後檢查（DEC-007）**：working-backwards、doc-coauthoring、governed-engineering-skills 的安裝程式完成後，檢查 hook 是否已安裝；沒有安裝就詢問使用者要不要安裝。
9. **hook 內容只問三選一（DEC-009）**：hook 不再另外提醒「每則工程請求先用 ask-matt」；新的討論開始時一律先問 working-backwards、ask-matt 或 doc-coauthoring，由使用者選，不由 AI 判斷是否為工程討論。
10. **安裝方式（DEC-016，取代 DEC-008）**：使用者同意安裝 hook 時，三個套件的安裝程式直接使用同一份內容（已下載的 repo 版本壓縮檔，或使用者手上的 repo）裡的 `discussion-picker-hook` 安裝程式，不另外下載；hook 版本跟著正在安裝的套件版本。提醒文字的原始碼只在 `discussion-picker-hook` 一處。
11. **名稱（DEC-010）**：獨立套件命名為 `discussion-picker-hook`（新討論開始時讓使用者挑選討論技能的 hook）。
12. **平台（DEC-011）**：只支援 Claude Code，先不支援 Codex。
13. **提醒內容改回兩件事（DEC-012，取代 DEC-009）**：hook 每則訊息提醒「工程請求先用 ask-matt」，並要求每次新的討論開始時先問 working-backwards、ask-matt 或 doc-coauthoring。
14. **重複提醒直接移除（DEC-013）**：安裝 discussion-picker-hook 時，自動移除使用者設定裡內容重複的 ask-matt 提醒 hook，不另外詢問；只移除指令內容與已知版本完全相同的 hook，其他 hook 不動。
15. **無人互動的安裝（DEC-014）**：沒有人可以回答時，不問也不裝 hook；照常完成原本套件的安裝，最後印一行提示說明可另外安裝 discussion-picker-hook。
16. **working-backwards 的交接選項（DEC-015）**：討論結束時的交接問題同時列出「交給 ask-matt」與「交給 doc-coauthoring 寫成文件」，另有「先停在這裡」「繼續用 working-backwards 討論」；計畫出現改程式碼或 repo 的步驟、或需要寫文件時提出；仍由使用者選，不自動交接。交給 doc-coauthoring 時帶上已談過的讀者、目的與成功樣貌，doc-coauthoring 不重問這些。

## User Stories

- 使用者要寫一份文件時，先釐清這份文件給誰、讀完要產生什麼結果，再開始寫內容。
- 使用者不需要在 working-backwards 與 doc-coauthoring 之間重複回答同樣的問題。

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | 寫文件時先用 working-backwards 討論文件的讀者、目的與成功樣貌，再進入撰寫。 |
| REQ-002 | doc-coauthoring 涵蓋原本 hackmd-note-writer 的 HackMD 筆記寫法；寫文件不再需要另外使用 hackmd-note-writer（DEC-002）。 |
| REQ-004 | 一般 Markdown 為預設；只有使用者表示要貼到 HackMD 時，輸出才加入 `[TOC]` 與 `###### tags:` 等 HackMD 專用語法（DEC-003）。 |
| REQ-005 | repo 不再包含 hackmd-note-writer 套件：移除 `hackmd-note-writer/`、它的兩個測試、`layout.yaml` 與 `architecture/manifest.yaml` 中的登記，以及根 `README.md` 的相關內容；SPEC-0067 不刪除（DEC-004）。 |
| REQ-006 | 整理既有討論成筆記時，doc-coauthoring 照常走完整三階段，不跳過收集背景與逐段撰寫；以既有討論為來源，不補充來源沒有的技術事實，並確認每個重點都有放進文件（DEC-005）。 |
| REQ-007 | 新討論開始時先問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring；選 doc-coauthoring 時直接進入它的三階段流程，不先經過 working-backwards（DEC-006，取代 REQ-001）。 |
| REQ-008 | 新增一個獨立小套件，只負責安裝與移除一個 `UserPromptSubmit` hook；提醒內容同時包含「每則工程請求先用 ask-matt」與「新討論開始時先問 working-backwards、ask-matt 或 doc-coauthoring」。working-backwards 的安裝程式不再寫入自己的 hook（修改 SPEC-0070 DEC-004），doc-coauthoring 也不寫（DEC-007）。 |
| REQ-009 | working-backwards、doc-coauthoring、governed-engineering-skills 的安裝程式完成安裝後，檢查 hook 是否已安裝；未安裝時詢問使用者是否安裝，使用者同意才安裝，拒絕時不影響原本的安裝結果（DEC-007）。 |
| REQ-010 | 獨立 hook 的提醒內容只要求：每次新的討論開始時，先問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring；不包含「每則工程請求先用 ask-matt」（DEC-009，取代 REQ-008 的提醒內容）。安裝、移除與「其他安裝程式不寫 hook」的要求維持 REQ-008。 |
| REQ-011 | 使用者同意安裝 hook 時，working-backwards、doc-coauthoring、governed-engineering-skills 的安裝程式從 `discussion-picker-hook` 的發布分支下載最新版安裝程式並執行；下載失敗時報告原因，不影響原本套件的安裝結果（DEC-008）。 |
| REQ-012 | 獨立套件名為 `discussion-picker-hook`，只支援 Claude Code；Codex 不安裝也不詢問（DEC-010、DEC-011）。 |
| REQ-013 | 獨立 hook 的提醒內容包含兩件事：每則工程請求先呼叫 `mattpocock-skills:ask-matt` 並遵循其流程；每次新的討論開始時先問使用者要用 working-backwards、ask-matt 還是 doc-coauthoring（DEC-012，取代 REQ-010）。 |
| REQ-014 | 安裝 discussion-picker-hook 時，自動移除 `~/.claude/settings.json` 中指令內容與已知 ask-matt 提醒完全相同的 hook，不詢問；內容不同或無法辨識的 hook 不動；移除後報告移除了哪一個（DEC-013）。 |
| REQ-015 | 三個套件的安裝程式在無人互動環境執行時，不詢問也不安裝 hook，原本的安裝照常完成，最後輸出一行提示說明可另外安裝 discussion-picker-hook（DEC-014）。 |
| REQ-016 | working-backwards 第 7 步的交接問題包含「交給 ask-matt」「交給 doc-coauthoring 寫成文件」「先停在這裡」「繼續用 working-backwards 討論」；在計畫有改程式碼或 repo 的步驟、或需要寫文件時提出；由使用者選擇，不自動交接；交給 doc-coauthoring 時帶上已回答的讀者、目的與成功樣貌，doc-coauthoring 不再重問（DEC-015）。 |
| REQ-017 | 使用者同意安裝 hook 時，working-backwards、doc-coauthoring、governed-engineering-skills 的安裝程式使用同一份已取得內容中的 `discussion-picker-hook` 安裝程式，不另外下載；內容中找不到它時報告原因，不影響原本套件的安裝結果（DEC-016，取代 REQ-011）。 |
| REQ-003 | 使用者沒有提供範例文件時，doc-coauthoring 產出的文件以 Markdown 語法呈現；提供範例文件時依範例的格式（DEC-002）。 |

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 待決定：working-backwards 與 doc-coauthoring 的分工（Q-001）。 |
| DEC-003 | 採用 Q-002@7 選項 1：預設一般 Markdown，要貼到 HackMD 時才加 HackMD 專用語法。 |
| DEC-004 | 使用者主動決定移除 hackmd-note-writer 套件。 |
| DEC-005 | 採用 Q-003@9 選項 2：整理既有討論也一律走完整三階段。 |
| DEC-006 | 採用 Q-004@11 選項 2：入口三選一（working-backwards、ask-matt、doc-coauthoring），hook 改成問三選一；取代 DEC-001。 |
| DEC-007 | 採用 Q-005@15 選項 1 並補充：hook 是新的獨立小套件；working-backwards、doc-coauthoring、governed-engineering-skills 安裝完成時檢查是否已安裝 hook，沒有就詢問要不要安裝。 |
| DEC-008 | 採用 Q-006@17 選項 1：呼叫獨立 hook 套件的安裝程式，從發布分支下載最新版安裝。 |
| DEC-009 | 使用者決定 hook 只問三選一，不另外提醒每則工程請求先用 ask-matt，免得 AI 判斷是否為工程討論；修改 DEC-007 所指的提醒內容。 |
| DEC-010 | 使用者請 AI 命名：`discussion-picker-hook`。 |
| DEC-011 | 使用者決定先不支援 Codex。 |
| DEC-012 | 使用者撤回 DEC-009：hook 仍要提醒每則工程請求先用 ask-matt，並加上新討論三選一；取代 DEC-009。 |
| DEC-013 | 採用 Q-007@20 選項 3：安裝時直接移除重複的個人 ask-matt 提醒，不另外詢問。 |
| DEC-014 | 採用 Q-008@22 選項 1：無人互動時不問也不裝，只印提示。 |
| DEC-015 | 回答 Q-009@24：working-backwards 結束時可交接給 ask-matt，也可交接給 doc-coauthoring（採用選項 1 並保留既有 ask-matt 交接）。 |
| DEC-016 | 採用 Q-010@28 選項 1：用同一份內容裡的 discussion-picker-hook 安裝程式，不另外下載；取代 DEC-008。 |
| DEC-002 | 採用 Q-001@5 選項 2：把 HackMD 格式併入 doc-coauthoring 作為輸出方式，停用 hackmd-note-writer；接受偏離上游版本。補充：沒有範例文件時都用 Markdown 語法呈現。 |

## Discussion Context

### DISC-001: 任務來源與目標

- **Situation:** SPEC-0070 確認後，使用者提出寫文件也要有 working-backwards。
- **Question:** 寫文件的流程要怎麼結合 working-backwards？
- **Options and tradeoffs:** 尚未提出選項。
- **User answer:** `我想把寫文件的技能也要有working-backwards。我的想法是先用working-backwards討論如何寫。寫完再交給doc-coauthoring。還是doc-coauthoring是不需要的?還是要先做working-backwards?`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001；分工另列 Q-001，實作順序另列後續問題。

### DISC-002: 寫文件是否也要 hook

- **Situation:** SPEC-0070 已發布；doc-coauthoring 沒有 hook。
- **Question:** 使用者提問，非對 Q-001 的回答。
- **Options and tradeoffs:** 候選建議（未採用）：若寫文件先經過 working-backwards，只需改它的提醒文字；只有寫文件直接進 doc-coauthoring 時才需要 doc-coauthoring 自己的 hook。使用者接著追問 hook 是什麼、是否要共用一個，已說明 hook 是每則訊息送出時自動注入的提醒，多個 hook 會多段提醒且可能互相矛盾。
- **User answer:** `我的想法是寫文件時，也需要追加hoot?`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-001（候選；hook 放在哪裡待入口與出口決定後再定）。

### DISC-003: 四個技能的用法

- **Situation:** 使用者要求先討論 working-backwards、doc-coauthoring、ask-matt、hackmd-note-writer 的用法。
- **Question:** 四個技能各在什麼時候用、如何接起來。
- **Options and tradeoffs:** 說明：working-backwards 用於想清楚要不要做；ask-matt 用於改程式；doc-coauthoring 寫給讀者的新文件；hackmd-note-writer 整理既有討論成 HackMD 筆記。使用者指出 hackmd-note-writer 也是寫給人看的文件，與 doc-coauthoring 目標重疊；比對後確認兩者部分重疊：doc-coauthoring 有讀者測試但不懂 HackMD 格式，hackmd-note-writer 只檢查覆蓋與格式、沒有讀者測試。
- **User answer:** `我認為hackmd-to-writer也是寫文件，也是要讓人看得懂，只是是用hackmd-to-writer的markdown寫。所以這算功能重複?`
- **Explicit rationale:** 兩者都要讓人看得懂，只是輸出語法不同。
- **Resulting impact:** DEC-002；Q-001 改為第 5 版，先決定兩個技能的重疊處理。

### DISC-004: hackmd-note-writer 與 doc-coauthoring 的重疊

- **Situation:** Q-001@5 待答。
- **Question:** hackmd-note-writer 和 doc-coauthoring 目標重疊（都要寫出讓人看得懂的文件），要怎麼處理？
- **Options and tradeoffs:** `分層接力：doc-coauthoring 負責內容（問背景、逐段寫、讀者測試），hackmd-note-writer 只負責輸出成 HackMD 格式；整理已結束的討論時仍可直接用 hackmd-note-writer（建議）`；`合併進 doc-coauthoring：把 HackMD 格式做成 doc-coauthoring 的輸出選項，停用 hackmd-note-writer；doc-coauthoring 是上游 Anthropic 技能，改動會偏離上游`；`合併進 hackmd-note-writer：在 hackmd-note-writer 加入問背景與讀者測試，寫文件都用它，不再使用 doc-coauthoring`
- **User answer:** `採用，就是如果沒有給範例文件時，都使用markdown語法呈現`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-002, REQ-002, REQ-003, AC-002, AC-003, Solution 第 1、2 點。

### DISC-005: HackMD 專用語法

- **Situation:** Q-002@7 待答。
- **Question:** 沒有範例文件時用的 Markdown，要不要包含 HackMD 專用語法（[TOC] 目錄、###### tags: 標籤）？
- **Options and tradeoffs:** `預設一般 Markdown，要貼到 HackMD 時才加：平常用一般 Markdown（GitHub 與 HackMD 都能正常顯示）；你說要貼到 HackMD 時，才加上 [TOC] 與 tags（建議）`；`一律 HackMD 格式：預設就加 [TOC] 與 tags；放到 GitHub 或其他地方時，[TOC] 會直接顯示成文字而不是目錄`；`每次寫文件時問一次：開始寫之前問你這份文件要放在哪裡，再決定格式`
- **User answer:** `預設一般 Markdown，要貼到 HackMD 時才加（建議）`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-003, REQ-004, AC-004, Solution 第 3 點。

### DISC-006: hackmd-note-writer 套件的去留

- **Situation:** 上一輪列出的後續問題之一，尚未提出選項。
- **Question:** hackmd-note-writer 套件要保留還是移除。
- **Options and tradeoffs:** 尚未提出選項，使用者直接決定。
- **User answer:** `移除`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-004, REQ-005, AC-005, Solution 第 4 點。

### DISC-007: 整理既有討論的寫法

- **Situation:** Q-003@9 待答；hackmd-note-writer 將移除，它「整理既有討論、不補新內容」的用法需要併入方式。
- **Question:** 「把已經結束的討論整理成筆記」這種用法，併入 doc-coauthoring 後要怎麼走？
- **Options and tradeoffs:** `加一個整理模式：你說「整理以上討論」或「整理成筆記」時，跳過開頭提問與腦力激盪，直接依主題重組現有內容；沿用原本的規則（每個重點都要有去處、不補來源沒有的事實），最後仍做讀者測試（建議）`；`一律走完整三階段：整理討論也從開頭提問開始，一段一段寫；比較慢，但流程只有一種`；`不併入：不再提供整理既有討論的用法，doc-coauthoring 只寫新文件`
- **User answer:** `走完整三階段`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-005, REQ-006, AC-006, Solution 第 5 點。

### DISC-008: 入口與出口

- **Situation:** Q-004@11 待答；hackmd-note-writer 將移除，剩三個技能。
- **Question:** 新討論開始時讓你從哪幾個技能選（入口），討論結束時列出哪些「接下來交給誰」（出口）？hook 跟著這個決定。
- **Options and tradeoffs:** `入口兩個、doc-coauthoring 當出口：開頭只問 working-backwards 或 ask-matt；working-backwards 結束時多一個「寫成文件（doc-coauthoring）」選項；只改 working-backwards 現有 hook 的提醒文字，不加新 hook（建議）`；`入口三選一：開頭問 working-backwards、ask-matt 或 doc-coauthoring；你一開始就說要寫文件時可直接進 doc-coauthoring，跳過 working-backwards；hook 改成問三選一`；`入口兩個、不加出口：doc-coauthoring 維持你自己說要寫文件時才用；它沒有 hook，可能像之前一樣被跳過`。選項 2 與 REQ-001 不一致，採用時需一併修改 REQ-001。
- **User answer:** `採用 2`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-006 取代 DEC-001；REQ-007 取代 REQ-001；AC-007；Solution 第 6 點。

### DISC-009: hook 的安裝方式

- **Situation:** Q-005 經過三次修訂。使用者要求只有一個 hook 同時提醒三選一、不特定放在哪個套件；追問 ask-matt 提醒是否會消失（不會，內容併入合併後的 hook）；表示看不懂 SPEC-0069（說明：SPEC-0069 是讓 mattpocock 外掛自帶 ask-matt 提醒）；提出 hook 要能獨立安裝。
- **Question:** 合併後的 hook（工程請求先用 ask-matt＋新討論先問三選一）要怎麼做成「想用的人再安裝」？
- **Options and tradeoffs:** `新的獨立小套件：只負責這一個 hook，有自己的安裝與移除程式；working-backwards 與 doc-coauthoring 的安裝程式都不再寫 hook；安裝時若發現你個人設定裡有內容相同的 ask-matt 提醒，先問你要不要移除（建議）`；`working-backwards 安裝程式的選用功能：裝技能時預設不寫 hook，安裝時問一次或加參數才寫入；不另開套件`；`只提供說明：README 附一段 hook 設定，想用的人自己貼進設定檔；不寫安裝程式`
- **User answer:** `我的想法是hook是新的獨立小套件，working-backwards、doc-coauthoring、governed-engineering-skills要安裝完時，也會一併檢查是否已安裝hook，沒有安裝就詢問要不要安裝hook`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-007, REQ-008, REQ-009, AC-008, AC-009, Solution 第 7、8 點；DISC-002 的 hook 候選由此定案。

### DISC-010: 同意後怎麼安裝 hook

- **Situation:** Q-006@17 待答。
- **Question:** 三個套件的安裝程式問你要不要裝 hook、你回答要時，要怎麼安裝？
- **Options and tradeoffs:** `呼叫獨立 hook 套件的安裝程式：從它的發布分支下載最新版再安裝；hook 的提醒文字只有一份，之後改文字只要更新這個套件；需要網路（建議）`；`每個套件內附一份 hook 安裝程式：不用網路，但三個套件各有一份副本，改提醒文字時三份都要一起更新並重新發布`；`只顯示安裝指令：不自動安裝，只印出獨立套件的安裝指令讓你自己執行`
- **User answer:** `採用。`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-008, REQ-011, AC-011, Solution 第 10 點。

### DISC-011: hook 的提醒內容

- **Situation:** 上一輪說明合併後的提醒同時包含「工程請求先用 ask-matt」和「新討論先問三選一」。
- **Question:** 使用者主動提出，非針對既有問題。
- **Options and tradeoffs:** 只問三選一時，討論中途出現的工程請求不再有每則訊息的 ask-matt 提醒；是否走 ask-matt 取決於開頭的選擇與 ask-matt 技能本身的觸發。
- **User answer:** `都直接問三選一，不然你還要判斷是否為工程討論`
- **Explicit rationale:** 避免由 AI 判斷是否為工程討論。
- **Resulting impact:** DEC-009, REQ-010, AC-010, Solution 第 9 點。

### DISC-012: 新套件名稱

- **Situation:** 列為後續問題。
- **Question:** 新套件的名稱。
- **Options and tradeoffs:** 使用者交由 AI 命名；提議 `discussion-picker-hook`，名稱說明它是 hook、用途是在新討論開始時挑選討論技能。
- **User answer:** `你想一個明確的名稱`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-010, REQ-012, Solution 第 11 點。

### DISC-013: Codex

- **Situation:** 列為後續問題。
- **Question:** Codex 是否適用。
- **Options and tradeoffs:** 尚未提出選項，使用者直接決定。
- **User answer:** `先不支援`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-011, REQ-012, AC-012, Solution 第 12 點。

### DISC-014: 撤回只問三選一

- **Situation:** DEC-009 決定 hook 只問三選一；回覆中說明代價是討論中途的工程請求不再有每則訊息的提醒。
- **Question:** 使用者主動提出，非針對既有問題。
- **Options and tradeoffs:** 保留每則工程請求的 ask-matt 提醒時，AI 仍需判斷訊息是否為工程請求；這與使用者目前個人設定的行為相同。
- **User answer:** `還是需要每則工程請求先用ask-matt`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-012 取代 DEC-009；REQ-013 取代 REQ-010；AC-013；Solution 第 13 點；Q-007 改為第 20 版。

### DISC-015: 重複的個人 ask-matt 提醒

- **Situation:** Q-007@20 待答；合併後的 hook 已包含使用者個人設定中的 ask-matt 提醒。
- **Question:** discussion-picker-hook 的提醒會包含「每則工程請求先用 ask-matt」，和你個人設定裡現有的那段提醒內容重複；裝了 discussion-picker-hook 之後，你個人的那段要怎麼處理？
- **Options and tradeoffs:** `安裝時問你：discussion-picker-hook 安裝程式發現這段重複的提醒時，先問你要不要移除，你同意才移除（建議）`；`不動它：兩段都保留，每則訊息裡「先用 ask-matt」會出現兩次`；`直接移除：安裝時自動移除這段重複的提醒，不另外詢問`
- **User answer:** `採用`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-013, REQ-014, AC-014, Solution 第 14 點。

### DISC-016: 無人互動的安裝

- **Situation:** Q-008@22 待答。
- **Question:** 安裝程式在沒有人可以回答的情況下執行時（例如自動化腳本或 CI），檢查到沒裝 hook 要怎麼辦？
- **Options and tradeoffs:** `不問也不裝：照常完成原本套件的安裝，最後印一行提示，說明可以另外安裝 discussion-picker-hook（建議）`；`不問直接裝：自動下載並安裝 discussion-picker-hook`；`看參數決定：加上 --with-hook 參數才安裝，沒加就不裝也不提示`
- **User answer:** `不問也不裝`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-014, REQ-015, AC-015, Solution 第 15 點。

### DISC-017: working-backwards 結束時的交接

- **Situation:** Q-009@24 待答；working-backwards 第 7 步目前只有交給 ask-matt 的交接。
- **Question:** working-backwards 討論結束、要決定接下來交給誰時，要不要多一個「交給 doc-coauthoring 寫成文件」的選項？
- **Options and tradeoffs:** `列出：結束時的選項多一個「交給 doc-coauthoring 寫成文件」，交接時把已經談過的讀者、目的、成功樣貌帶過去，doc-coauthoring 不必重問；仍由你選，不自動交接（建議）`；`不列：要寫文件時，你再開一個新討論，從開頭三選一選 doc-coauthoring`；`自動交接：結論是要寫文件時直接交給 doc-coauthoring，不問你；這會推翻 SPEC-0070「交接一律由你選、不自動交接」的決定`
- **User answer:** `working-backwards也可以交接給ask-matt`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-015, REQ-016, AC-016, Solution 第 16 點；解讀為採用選項 1，並保留既有的 ask-matt 交接，於整體確認時請使用者核對。

### DISC-018: 整體確認的回覆

- **Situation:** 第 26 版整理完整範圍請使用者確認。
- **Question:** 這份 SPEC 的內容正確嗎？可以定稿嗎？
- **Options and tradeoffs:** 使用者逐點回覆，尚未定稿。
- **User answer:** `正確`（working-backwards 結束時可交給 ask-matt 與 doc-coauthoring 的解讀）；`我的想法是都在同一個skills內，為何需要另外安裝`（針對 DEC-008 的下載安裝）；`我會在governed-engineering-skills安裝`（針對直接在 Claude Code 安裝外掛不會檢查的限制）
- **Explicit rationale:** 所有套件都在同一個 skills repo。
- **Resulting impact:** DEC-015 的解讀獲確認；直接在 Claude Code 安裝外掛不檢查的限制可接受（使用者會用 governed-engineering-skills 安裝程式）；DEC-008 的安裝方式重新提問（Q-010）。

### DISC-019: hook 安裝程式的來源

- **Situation:** Q-010@28 待答；使用者指出所有套件都在同一個 skills repo，安裝程式本來就下載整個 repo 壓縮檔。
- **Question:** 你同意安裝 hook 時，要從哪裡取得 discussion-picker-hook 的安裝程式？
- **Options and tradeoffs:** `用同一份內容裡的：安裝程式本來就下載整個 repo（或從你手上的 repo 執行），裡面已有 discussion-picker-hook，直接用它安裝，不另外下載；hook 的版本跟著你正在安裝的那個套件版本走（建議）`；`另外下載最新版：維持原本的 DEC-008，從 discussion-picker-hook 的發布分支下載最新版；永遠是最新提醒，但多一次下載`；`只由 governed-engineering-skills 安裝：只有它的安裝程式檢查並安裝 hook，working-backwards 與 doc-coauthoring 不檢查`
- **User answer:** `用同一份內容裡的`
- **Explicit rationale:** 所有套件都在同一個 skills repo。
- **Resulting impact:** DEC-016 取代 DEC-008；REQ-017 取代 REQ-011；AC-017；Solution 第 10 點。

## Acceptance Criteria

| ID | Requirements | Criterion | Validation Method | Evidence |
|---|---|---|---|---|
| AC-001 | REQ-001 | REQ-001 已由 REQ-007 取代，改由 AC-007 驗收。 | 不另驗收 | pending |
| AC-002 | REQ-002 | doc-coauthoring 的技能內容包含 HackMD 筆記寫法（目錄、標籤、數學式、程式碼區塊與輸出驗證）；使用流程不再引導使用 hackmd-note-writer。 | 技能契約測試；細節待後續決策 | pending |
| AC-004 | REQ-004 | 技能規則寫明預設一般 Markdown，只有要貼到 HackMD 時才加 HackMD 專用語法。 | 技能契約測試檢查規則文字 | pending |
| AC-005 | REQ-005 | `git ls-files` 不再列出 `hackmd-note-writer/` 與兩個 hackmd 測試；layout gate 通過；README 不再提到該套件；SPEC-0067 仍存在。 | git 檢查與 layout gate | pending |
| AC-006 | REQ-006 | 技能規則寫明整理既有討論也走三階段、不補來源沒有的事實、檢查每個重點都有去處。 | 技能契約測試檢查規則文字；實際整理一次討論由使用者手動確認 | pending |
| AC-007 | REQ-007 | hook 提醒文字列出 working-backwards、ask-matt、doc-coauthoring 三個選項；選 doc-coauthoring 時直接進入它的流程。 | 執行 hook 指令比對輸出；實際新對話由使用者手動確認 | pending |
| AC-008 | REQ-008 | 獨立套件安裝後 `~/.claude/settings.json` 只有一個由它寫入的 hook，輸出同時包含 ask-matt 與三選一提醒；移除後該 hook 消失、其他 hook 不變；working-backwards 與 doc-coauthoring 安裝後不寫 hook。 | 安裝程式測試（暫存 HOME），並執行 hook 指令比對輸出 | pending |
| AC-009 | REQ-009 | 三個套件安裝完成後：hook 已安裝時不詢問；未安裝時詢問；回答否時不寫入 hook 且安裝結果成功。 | 三個安裝程式的測試（暫存 HOME，模擬回答） | pending |
| AC-010 | REQ-010 | hook 指令輸出只要求新討論開始時問三選一，列出三個技能，不包含每則工程請求先用 ask-matt 的要求。 | 執行 hook 指令比對輸出；實際新對話由使用者手動確認 | pending |
| AC-011 | REQ-011 | 同意安裝時下載並執行 `discussion-picker-hook` 安裝程式；模擬下載失敗時顯示原因，原本套件安裝仍成功。 | 三個安裝程式的測試（暫存 HOME，模擬下載） | pending |
| AC-012 | REQ-012 | 套件目錄與發布名稱為 `discussion-picker-hook`；選 Codex 安裝時不詢問也不寫 hook。 | 套件與安裝程式測試 | pending |
| AC-013 | REQ-013 | hook 指令輸出同時包含「工程請求先用 ask-matt」與「新討論先問三選一（列出三個技能）」。 | 執行 hook 指令比對輸出；實際對話由使用者手動確認 | pending |
| AC-014 | REQ-014 | 暫存設定含已知 ask-matt 提醒與其他 hook 時，安裝後已知提醒被移除、其他 hook 保留，並輸出移除報告；內容稍有不同的 hook 不被移除。 | 安裝程式測試（暫存 HOME） | pending |
| AC-015 | REQ-015 | 以無互動方式（stdin 非終端機）執行三個安裝程式時，不詢問、不寫 hook、安裝成功，輸出包含 discussion-picker-hook 的提示。 | 三個安裝程式的測試（暫存 HOME，stdin 非終端機） | pending |
| AC-016 | REQ-016 | working-backwards 技能第 7 步列出四個交接選項、寫明不自動交接、交給 doc-coauthoring 時帶上已回答內容。 | 技能契約測試檢查規則文字；實際交接由使用者手動確認 | pending |
| AC-017 | REQ-017 | 同意安裝時不發出額外網路下載，而是執行同一份內容中的 discussion-picker-hook 安裝程式；內容缺少它時顯示原因，原本套件安裝仍成功。 | 三個安裝程式的測試（暫存 HOME，模擬內容與缺檔） | pending |
| AC-003 | REQ-003 | 沒有範例文件時產出 Markdown；提供範例文件時依範例格式。 | 技能契約測試檢查規則文字；實際寫一份文件由使用者手動確認 | pending |

## Acceptance Mapping

```json
{
  "AC-001": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "REQ-001 已由 REQ-007 取代；以 AC-007 的 hook 輸出與技能測試在主機上驗證。"
  },
  "AC-002": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "doc-coauthoring 技能文字的契約測試在主機上執行，檢查 HackMD 寫法已併入且不再引導使用 hackmd-note-writer。"
  },
  "AC-003": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "技能契約測試在主機上檢查預設 Markdown 與依範例格式的規則文字；實際寫文件由使用者手動確認。"
  },
  "AC-004": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "技能契約測試在主機上檢查只有要貼到 HackMD 時才加 HackMD 專用語法的規則文字。"
  },
  "AC-005": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在主機上用 git ls-files、README 文字檢查與 layout gate 確認 hackmd-note-writer 已移除且 SPEC-0067 保留。"
  },
  "AC-006": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "技能契約測試在主機上檢查整理既有討論也走三階段、不補事實、每個重點有去處的規則文字。"
  },
  "AC-007": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在主機上以 sh 與 PowerShell 執行 hook 指令比對輸出包含三選一；實際新對話由使用者手動確認。"
  },
  "AC-008": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在暫存 HOME 執行 discussion-picker-hook 安裝與移除程式，檢查 settings.json 只增減自己的 hook，並確認 working-backwards、doc-coauthoring 安裝不寫 hook。"
  },
  "AC-009": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在暫存 HOME 以模擬回答執行三個安裝程式，檢查已安裝不問、未安裝會問、回答否不寫入且安裝成功。"
  },
  "AC-010": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "REQ-010 已由 REQ-013 取代；以 AC-013 的 hook 輸出比對在主機上驗證。"
  },
  "AC-011": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "REQ-011 已由 REQ-017 取代；以 AC-017 的安裝程式測試在主機上驗證。"
  },
  "AC-012": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在主機上檢查套件目錄與發布名稱，並以 Codex 目標執行 governed-engineering-skills 安裝程式確認不詢問也不寫 hook。"
  },
  "AC-013": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在主機上以 sh 與 PowerShell 執行 hook 指令，比對輸出同時包含 ask-matt 提醒與三選一。"
  },
  "AC-014": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在暫存 HOME 準備含已知 ask-matt 提醒與其他 hook 的設定，執行安裝程式檢查只移除完全相同的那一個並輸出報告。"
  },
  "AC-015": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在暫存 HOME 以非終端機 stdin 執行三個安裝程式，檢查不詢問、不寫 hook、安裝成功並輸出提示。"
  },
  "AC-016": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "working-backwards 技能文字的契約測試在主機上檢查第 7 步四個交接選項、不自動交接與帶上已回答內容；實際交接由使用者手動確認。"
  },
  "AC-017": {
    "evidence_claims": [
      "host-semantics"
    ],
    "rationale": "在暫存 HOME 以模擬內容執行三個安裝程式，檢查同意安裝時不發出網路下載、使用同一份內容的安裝程式，缺檔時報告原因且安裝成功。"
  }
}
```

## Relationships

| Source | Relation | Target |
|---|---|---|
| REQ-001 | depends_on | DEC-001 |
| REQ-002 | depends_on | DEC-002 |
| REQ-003 | depends_on | DEC-002 |
| REQ-004 | depends_on | DEC-003 |
| REQ-005 | depends_on | DEC-004 |
| REQ-006 | depends_on | DEC-005 |
| REQ-007 | depends_on | DEC-006 |
| REQ-008 | depends_on | DEC-007 |
| REQ-009 | depends_on | DEC-007 |
| REQ-010 | depends_on | DEC-009 |
| REQ-010 | refines | REQ-008 |
| REQ-011 | depends_on | DEC-008 |
| REQ-012 | depends_on | DEC-010 |
| REQ-012 | depends_on | DEC-011 |
| REQ-013 | depends_on | DEC-012 |
| DEC-012 | supersedes | DEC-009 |
| REQ-013 | supersedes | REQ-010 |
| REQ-014 | depends_on | DEC-013 |
| REQ-015 | depends_on | DEC-014 |
| REQ-016 | depends_on | DEC-015 |
| REQ-017 | depends_on | DEC-016 |
| DEC-016 | supersedes | DEC-008 |
| REQ-017 | supersedes | REQ-011 |
| DEC-006 | supersedes | DEC-001 |
| REQ-007 | supersedes | REQ-001 |

## Out of Scope

- 修改 SPEC-0070 已確認的內容（如需修改，走 reopen 或後繼 SPEC）。

## Open Decisions

- None.

## Routing/Gates

- grilling
- spec-governance
- TDD
- Code review

## Question Record

```json
{
  "question_id": "Q-007",
  "history": [
    {
      "action": "revise",
      "question": {
        "id": "Q-001",
        "version": 2,
        "question": "寫文件時，working-backwards 和 doc-coauthoring 要怎麼分工？",
        "options": [
          "接力：working-backwards 先問讀者、目的、成功樣貌與 FAQ，寫進 SPEC；交給 doc-coauthoring 時跳過已回答的 Stage 1 初始問題，從收集資訊與 Stage 2 撰寫、Stage 3 讀者測試繼續（建議）",
          "不用 doc-coauthoring：working-backwards 自己負責逐段撰寫與讀者測試",
          "只用 doc-coauthoring：在它的 Stage 1 加入新聞稿與 FAQ 問題，不經過 working-backwards"
        ]
      },
      "source_ref": "chat:2026-12-14:reply-spec0071-hook",
      "user_text": "我的想法是寫文件時，也需要追加hoot?"
    },
    {
      "action": "revise",
      "question": {
        "id": "Q-001",
        "version": 3,
        "question": "寫文件時，working-backwards 和 doc-coauthoring 要怎麼分工，hook 要放在哪裡？",
        "options": [
          "接力，共用一個 hook：working-backwards 先問讀者、目的、成功樣貌與 FAQ 並寫進 SPEC，第 7 步多一個「交給 doc-coauthoring」選項，doc-coauthoring 跳過已回答的 Stage 1 初始問題；不另加 hook，只把 working-backwards 現有 hook 的提醒改成也涵蓋寫文件（建議）",
          "接力，再加 doc-coauthoring 自己的 hook：分工同上，另外 doc-coauthoring 的安裝程式也加一個 UserPromptSubmit hook；每則訊息會注入兩段提醒",
          "只用 doc-coauthoring，加它自己的 hook：在 Stage 1 加入新聞稿與 FAQ 問題，寫文件不經過 working-backwards"
        ],
        "kind": "choice"
      },
      "source_ref": "chat:2026-12-14:discuss-four-skills",
      "user_text": "我們先討論working-backwards 和 doc-coauthoring、matt、hackmd to write的用法"
    },
    {
      "action": "revise",
      "question": {
        "id": "Q-001",
        "version": 4,
        "question": "working-backwards、ask-matt、doc-coauthoring、hackmd-note-writer 四個技能，哪些當「入口」（新討論開始時問要用哪個），哪些當「出口」（討論結束時問要不要交給它）？",
        "options": [
          "入口兩個、出口兩個：入口只問 working-backwards 或 ask-matt；doc-coauthoring 與 hackmd-note-writer 都當出口，在討論結束時一起列出「寫成文件」「整理成 HackMD 筆記」的選項（建議）",
          "入口四選一：新討論開始時直接問要用四個技能中的哪一個",
          "入口兩個、只加 doc-coauthoring 當出口：hackmd-note-writer 維持你自己說「整理成筆記」時才用"
        ],
        "kind": "choice"
      },
      "source_ref": "chat:2026-12-14:hackmd-vs-doc-coauthoring",
      "user_text": "我認為hackmd-to-writer也是寫文件，也是要讓人看得懂，只是是用hackmd-to-writer的markdown寫。所以這算功能重複?"
    },
    {
      "action": "revise",
      "question": {
        "id": "Q-005",
        "version": 13,
        "question": "問「三選一」的 hook 要放在哪個套件？",
        "options": [
          "放在 working-backwards：把它安裝程式寫入的 hook 從兩選一改成三選一，只有一段提醒；提醒寫明沒安裝 doc-coauthoring 時略過該選項（建議）",
          "兩個套件各一個：working-backwards 的 hook 改成三選一，doc-coauthoring 的安裝程式另加一個「寫文件時用 doc-coauthoring」的 hook；每則訊息會有兩段提醒，內容部分重複",
          "併入 SPEC-0069 的 ask-matt 外掛 hook：一個 hook 同時負責 ask-matt 提醒與三選一，不必另外安裝；要等 SPEC-0069 討論完，且工程外掛會提到其他套件"
        ]
      },
      "source_ref": "chat:2026-12-14:one-hook-no-package",
      "user_text": "還是一個hook同時提醒三選一?不要特別放在哪個。我看不懂SPEC-0069的用法"
    },
    {
      "action": "revise",
      "question": {
        "id": "Q-005",
        "version": 14,
        "question": "只留一個 hook，同時提醒「工程請求先用 ask-matt」與「新討論先問三選一」；這個 hook 由誰寫進設定檔？",
        "options": [
          "由 working-backwards 的安裝程式寫入：安裝時寫入這一個合併後的 hook，並移除你個人設定裡現有的 ask-matt 提醒（它的內容已包含在新提醒裡）；別人安裝也會得到同樣的提醒（建議）",
          "只放在你的個人設定：把你現有的 ask-matt 提醒改成合併後的內容，working-backwards 安裝程式不再寫 hook；只在你這台電腦有效，別人要自己手動加",
          "兩個都保留：你個人的 ask-matt 提醒不動，working-backwards 安裝程式另寫三選一的提醒；每則訊息會有兩段提醒"
        ],
        "kind": "choice"
      },
      "source_ref": "chat:2026-12-14:hook-standalone-install",
      "user_text": "所以這個就沒了?／可以獨力安裝，有要使用，使用者再安裝?"
    },
    {
      "action": "revise",
      "question": {
        "id": "Q-007",
        "version": 19,
        "question": "你個人設定裡現有的「每則工程請求先用 ask-matt」提醒，在裝了 discussion-picker-hook 之後要怎麼處理？",
        "options": [
          "安裝時問你：discussion-picker-hook 安裝程式發現這段提醒時，先問你要不要移除，你同意才移除（建議）",
          "不動它：兩段提醒並存，每則工程請求仍會提醒 ask-matt，等於保留由 AI 判斷是否為工程請求",
          "直接移除：安裝時自動移除這段提醒，不另外詢問"
        ]
      },
      "source_ref": "chat:2026-12-14:keep-ask-matt-every-request",
      "user_text": "還是需要每則工程請求先用ask-matt"
    }
  ],
  "failed_surfaces": {}
}
```

## Revision History

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-12-14 | 草稿：記錄需求、doc-coauthoring 三階段與重疊之處。 |
| 6 | 2026-12-14 | 採用 Q-001@5：HackMD 寫法併入 doc-coauthoring，沒有範例文件時用 Markdown（DEC-002）；補充 SPEC-0070 已發布、hackmd-note-writer 與 hook 的事實（DISC-002 至 DISC-004）。 |
| 8 | 2026-12-14 | 採用 Q-002@7：預設一般 Markdown（DEC-003）；使用者決定移除 hackmd-note-writer 套件（DEC-004）。 |
| 10 | 2026-12-14 | 採用 Q-003@9：整理既有討論也走完整三階段（DEC-005）。 |
| 12 | 2026-12-14 | 採用 Q-004@11：入口三選一（DEC-006 取代 DEC-001，REQ-007 取代 REQ-001）。 |
| 16 | 2026-12-14 | 採用 Q-005@15：hook 為獨立小套件，三個套件安裝完成時檢查並詢問（DEC-007）。 |
| 18 | 2026-12-14 | 採用 Q-006@17（DEC-008）；hook 只問三選一（DEC-009）；命名 `discussion-picker-hook`（DEC-010）；不支援 Codex（DEC-011）。 |
| 21 | 2026-12-14 | 撤回只問三選一（DEC-012 取代 DEC-009）；採用 Q-007@20：直接移除重複的個人 ask-matt 提醒（DEC-013）。 |
| 23 | 2026-12-14 | 採用 Q-008@22：無人互動時不問也不裝（DEC-014）。 |
| 25 | 2026-12-14 | 回答 Q-009@24：交接選項同時有 ask-matt 與 doc-coauthoring（DEC-015）。 |
| 27 | 2026-12-14 | 記錄整體確認的回覆（DISC-018）；補充安裝程式下載整個 repo zip 的事實。 |
| 29 | 2026-12-14 | 採用 Q-010@28：用同一份內容裡的 hook 安裝程式（DEC-016 取代 DEC-008）。 |
| 30 | 2026-12-14 | 補充兩種安裝方式的事實：doc-coauthoring 也能用外掛指令直接安裝而不檢查 hook。 |
| 32 | 2026-12-14 | Open Decisions 標為 None；新增 Acceptance Mapping，每條驗收條件以主機測試（host-semantics）驗證並寫明理由。 |

## Current Specification

See Problem, Solution, Requirements and Acceptance Criteria above.

## Decision History

See Decisions, Discussion Context and the sourced Discussion History below.

## Pending Discussion

None.

## Completeness Gaps

None.

<!-- spec-audit:start -->
## Discussion History



### Source and Revision Audit

```jsonl
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"fc72ed26e507b3b9e87ccca5e1f3667840a6ba0d9cf2900e0e00616f0292bc5f","event_type":"start","event_version":1,"open_decisions":["Q-001：working-backwards 與 doc-coauthoring 的分工。","後續：實作順序（是否等 SPEC-0070 完成）、要改哪個套件。"],"previous_event_hash":null,"previous_snapshot_hash":null,"recorded_at":"2026-12-14T02:44:44.543443+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":1,"snapshot_hash":"7bda84836ca919affe8a896a2946716f7471c7d3c957df8b392f3e25f27c16cc","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"1f3a746c02e66734a9007505dab2defe393a6deb5effd9963a0087c38160359a","event_type":"reconcile","event_version":1,"open_decisions":["Q-001：working-backwards 與 doc-coauthoring 的分工。","後續：實作順序（是否等 SPEC-0070 完成）、要改哪個套件。","Q-001@2"],"previous_event_hash":"fc72ed26e507b3b9e87ccca5e1f3667840a6ba0d9cf2900e0e00616f0292bc5f","previous_snapshot_hash":"7bda84836ca919affe8a896a2946716f7471c7d3c957df8b392f3e25f27c16cc","recorded_at":"2026-12-14T02:44:53.387834+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":2,"snapshot_hash":"5d2921ea9e8f1602097fc9d184d0020c86ce0c9d15bbb189d390e12031be5d5e","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"95799ba83a32cf69a25bdc2e1a4f2e85d78d45faaeab466c72c259614d05756d","event_type":"reconcile","event_version":1,"open_decisions":["Q-001：working-backwards 與 doc-coauthoring 的分工。","後續：實作順序（是否等 SPEC-0070 完成）、要改哪個套件。","Q-001@3"],"previous_event_hash":"1f3a746c02e66734a9007505dab2defe393a6deb5effd9963a0087c38160359a","previous_snapshot_hash":"5d2921ea9e8f1602097fc9d184d0020c86ce0c9d15bbb189d390e12031be5d5e","recorded_at":"2026-12-14T06:10:14.508197+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":3,"snapshot_hash":"138d6ae7a71beac5ec9f6703cfd8e1300b37840e2789aa8b318f1d63ec4bbdbf","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"70bb8dbb7699cfe095354ec58928f8e6fb86dbea250273ce5466065fb56b4679","event_type":"reconcile","event_version":1,"open_decisions":["Q-001：working-backwards 與 doc-coauthoring 的分工。","後續：實作順序（是否等 SPEC-0070 完成）、要改哪個套件。","Q-001@4"],"previous_event_hash":"95799ba83a32cf69a25bdc2e1a4f2e85d78d45faaeab466c72c259614d05756d","previous_snapshot_hash":"138d6ae7a71beac5ec9f6703cfd8e1300b37840e2789aa8b318f1d63ec4bbdbf","recorded_at":"2026-12-14T07:17:06.185584+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":4,"snapshot_hash":"1956e217d82e4028f740b9d1d93cfee2c33f61d5dd698278a08cb3a40cf38af3","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"39a298019e754aeb151c1b91a98e48faefb6ea0bf4eececbf40cfc30c91be798","event_type":"reconcile","event_version":1,"open_decisions":["Q-001：working-backwards 與 doc-coauthoring 的分工。","後續：實作順序（是否等 SPEC-0070 完成）、要改哪個套件。","Q-001@5"],"previous_event_hash":"70bb8dbb7699cfe095354ec58928f8e6fb86dbea250273ce5466065fb56b4679","previous_snapshot_hash":"1956e217d82e4028f740b9d1d93cfee2c33f61d5dd698278a08cb3a40cf38af3","recorded_at":"2026-12-14T07:20:37.863430+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":5,"snapshot_hash":"8e0180d8099589597c77571db0d90cf23ee794433aea5d727001ad53f64a6e5e","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-002","AC-003","DEC-002","DISC-002","DISC-003","DISC-004","REQ-002","REQ-003"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-002","AC-003","DEC-002","DISC-002","DISC-003","DISC-004","REQ-002","REQ-003"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"df44c75d5efb425127e344916c201527e6c4591023d6586846df5b34eaeaf6f1","event_type":"reconcile","event_version":1,"open_decisions":["後續：Markdown 是否包含 HackMD 專用語法；hackmd-note-writer 套件的去留；整理既有討論的寫法如何併入；入口與出口（DEC-001）；hook 放在哪裡（DISC-002）。"],"previous_event_hash":"39a298019e754aeb151c1b91a98e48faefb6ea0bf4eececbf40cfc30c91be798","previous_snapshot_hash":"8e0180d8099589597c77571db0d90cf23ee794433aea5d727001ad53f64a6e5e","recorded_at":"2026-12-14T07:28:20.363179+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"}],"revision":6,"snapshot_hash":"1bae59d8d3c1bf075d3584c091e05457304c25bb9bb1e59f2dc4f27e0aa70824","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f3abc4e921b70578c2d539584e70f01614074f794d43e20551775c3effb67322","event_type":"reconcile","event_version":1,"open_decisions":["後續：Markdown 是否包含 HackMD 專用語法；hackmd-note-writer 套件的去留；整理既有討論的寫法如何併入；入口與出口（DEC-001）；hook 放在哪裡（DISC-002）。","Q-002@7"],"previous_event_hash":"df44c75d5efb425127e344916c201527e6c4591023d6586846df5b34eaeaf6f1","previous_snapshot_hash":"1bae59d8d3c1bf075d3584c091e05457304c25bb9bb1e59f2dc4f27e0aa70824","recorded_at":"2026-12-14T07:28:31.064619+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"}],"revision":7,"snapshot_hash":"95b64cea569f2cd2e0595db7f3774d84f82bd62238aec219e76c2c5a8d82beef","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-004","AC-005","DEC-003","DEC-004","DISC-005","DISC-006","REQ-004","REQ-005"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-004","AC-005","DEC-003","DEC-004","DISC-005","DISC-006","REQ-004","REQ-005"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f0f82badc6dbc752c6ca5c294f9bb67670a886421bc9738b13ede0da9ac1de51","event_type":"reconcile","event_version":1,"open_decisions":["後續：整理既有討論成筆記的寫法如何併入 doc-coauthoring；入口與出口（DEC-001）；hook 放在哪裡（DISC-002）。"],"previous_event_hash":"f3abc4e921b70578c2d539584e70f01614074f794d43e20551775c3effb67322","previous_snapshot_hash":"95b64cea569f2cd2e0595db7f3774d84f82bd62238aec219e76c2c5a8d82beef","recorded_at":"2026-12-14T07:34:53.145434+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"}],"revision":8,"snapshot_hash":"01838efad1f55904d0af6aa3cbfaca8c245d68b7ce226d3e142efce05ce7d8f0","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"3da841e5eb125f76d8558ffe72c950dad8f5618a50324758b6c16135bf7ef114","event_type":"reconcile","event_version":1,"open_decisions":["後續：整理既有討論成筆記的寫法如何併入 doc-coauthoring；入口與出口（DEC-001）；hook 放在哪裡（DISC-002）。","Q-003@9"],"previous_event_hash":"f0f82badc6dbc752c6ca5c294f9bb67670a886421bc9738b13ede0da9ac1de51","previous_snapshot_hash":"01838efad1f55904d0af6aa3cbfaca8c245d68b7ce226d3e142efce05ce7d8f0","recorded_at":"2026-12-14T07:35:02.337583+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"}],"revision":9,"snapshot_hash":"bd32ac46ff382f30bfcc1c8c29772b57d2ac652f3f44bff2b06c8e7566124516","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-006","DEC-005","DISC-007","REQ-006"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-006","DEC-005","DISC-007","REQ-006"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"8c5ba8b4119c0e212b99b282e219f360f9c2939985693be3d33d3369ad7ec018","event_type":"reconcile","event_version":1,"open_decisions":["後續：入口與出口（DEC-001），以及 hook 放在哪裡（DISC-002）。"],"previous_event_hash":"3da841e5eb125f76d8558ffe72c950dad8f5618a50324758b6c16135bf7ef114","previous_snapshot_hash":"bd32ac46ff382f30bfcc1c8c29772b57d2ac652f3f44bff2b06c8e7566124516","recorded_at":"2026-12-14T07:36:58.221100+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"}],"revision":10,"snapshot_hash":"580728dae02996c041c689072a005e87b8c8ce63208205384d7dcb3b79681b32","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"a8a51f542e5dc2bc374a7c6a9ce9a886e77e43c545c8805cb863f83327a52522","event_type":"reconcile","event_version":1,"open_decisions":["後續：入口與出口（DEC-001），以及 hook 放在哪裡（DISC-002）。","Q-004@11"],"previous_event_hash":"8c5ba8b4119c0e212b99b282e219f360f9c2939985693be3d33d3369ad7ec018","previous_snapshot_hash":"580728dae02996c041c689072a005e87b8c8ce63208205384d7dcb3b79681b32","recorded_at":"2026-12-14T07:37:04.958968+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"}],"revision":11,"snapshot_hash":"18bb413d0807a56085feca533479f9632ea851cd25b3448bf2a7ca07c7283e0e","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-007","DEC-006","DISC-008","REQ-007"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-007","DEC-006","DISC-008","REQ-007"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"feabcf59d6431f85a0a4b40cc747128f5c2ee8019ec83e39e212d13f3568737d","event_type":"reconcile","event_version":1,"open_decisions":["後續：hook 放在哪個套件（DISC-002）；working-backwards 結束時是否也列出「寫成文件（doc-coauthoring）」。"],"previous_event_hash":"a8a51f542e5dc2bc374a7c6a9ce9a886e77e43c545c8805cb863f83327a52522","previous_snapshot_hash":"18bb413d0807a56085feca533479f9632ea851cd25b3448bf2a7ca07c7283e0e","recorded_at":"2026-12-14T07:38:45.870556+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":12,"snapshot_hash":"a697dd4c755b7536865576ac2de9fa50aa71ce81bbe12d44dad38d9d16a9c5b8","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f72fd2cdb692d6ea88625ae0bd40ed51f528de9e77bacef6d9c6debfb8d8c618","event_type":"reconcile","event_version":1,"open_decisions":["後續：hook 放在哪個套件（DISC-002）；working-backwards 結束時是否也列出「寫成文件（doc-coauthoring）」。","Q-005@13"],"previous_event_hash":"feabcf59d6431f85a0a4b40cc747128f5c2ee8019ec83e39e212d13f3568737d","previous_snapshot_hash":"a697dd4c755b7536865576ac2de9fa50aa71ce81bbe12d44dad38d9d16a9c5b8","recorded_at":"2026-12-14T07:38:55.517179+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":13,"snapshot_hash":"d160b56db2b6ff57976f80445daf64d68d85698e6b59ed23095babbe07cae406","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"9b17b52cdf6957f15f617025c15d78a0805b9f1bfb8323233b24ff687e95212a","event_type":"reconcile","event_version":1,"open_decisions":["後續：hook 放在哪個套件（DISC-002）；working-backwards 結束時是否也列出「寫成文件（doc-coauthoring）」。","Q-005@14"],"previous_event_hash":"f72fd2cdb692d6ea88625ae0bd40ed51f528de9e77bacef6d9c6debfb8d8c618","previous_snapshot_hash":"d160b56db2b6ff57976f80445daf64d68d85698e6b59ed23095babbe07cae406","recorded_at":"2026-12-14T07:41:18.712124+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":14,"snapshot_hash":"6f982e8bcb19862d56a7363523f705ad6ade501795c33f36ecf25946d14262c4","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"eefeaf3b8b50a959c4d88bb241da81a18f85623975b75f34bdc2e753c6f04f36","event_type":"reconcile","event_version":1,"open_decisions":["後續：hook 放在哪個套件（DISC-002）；working-backwards 結束時是否也列出「寫成文件（doc-coauthoring）」。","Q-005@15"],"previous_event_hash":"9b17b52cdf6957f15f617025c15d78a0805b9f1bfb8323233b24ff687e95212a","previous_snapshot_hash":"6f982e8bcb19862d56a7363523f705ad6ade501795c33f36ecf25946d14262c4","recorded_at":"2026-12-14T07:44:19.516480+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":15,"snapshot_hash":"59565c67dfcef4dabe981aac0792bd624383a76e00faa3df0b35e683ca9683fe","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-008","AC-009","DEC-007","DISC-009","REQ-008","REQ-009"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-008","AC-009","DEC-007","DISC-009","REQ-008","REQ-009"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"158acc5f67e5ef2449257cca3a59da04dfc745889e2dbe083304db50be065b09","event_type":"reconcile","event_version":1,"open_decisions":["後續：使用者同意後怎麼安裝 hook；與個人 ask-matt 提醒重複的處理；無人互動的安裝要不要問；新套件名稱；Codex 是否適用；working-backwards 結束時是否列出「寫成文件」。"],"previous_event_hash":"eefeaf3b8b50a959c4d88bb241da81a18f85623975b75f34bdc2e753c6f04f36","previous_snapshot_hash":"59565c67dfcef4dabe981aac0792bd624383a76e00faa3df0b35e683ca9683fe","recorded_at":"2026-12-14T07:48:38.754851+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":16,"snapshot_hash":"ea4f5f03628a7ef609679604adac32e0bbaadd0aec013d31e329a0d4af22ed10","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"dc73952bce6c91b349971d64f9b539f6cf69862d89b58a1952a3a4572a317ddf","event_type":"reconcile","event_version":1,"open_decisions":["後續：使用者同意後怎麼安裝 hook；與個人 ask-matt 提醒重複的處理；無人互動的安裝要不要問；新套件名稱；Codex 是否適用；working-backwards 結束時是否列出「寫成文件」。","Q-006@17"],"previous_event_hash":"158acc5f67e5ef2449257cca3a59da04dfc745889e2dbe083304db50be065b09","previous_snapshot_hash":"ea4f5f03628a7ef609679604adac32e0bbaadd0aec013d31e329a0d4af22ed10","recorded_at":"2026-12-14T07:48:45.670134+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":17,"snapshot_hash":"cb6176e4367efec7f76891627f3a19a0c4a25652c643278303b006ac9d57f7f2","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-010","AC-011","AC-012","DEC-008","DEC-009","DEC-010","DEC-011","DISC-010","DISC-011","DISC-012","DISC-013","REQ-010","REQ-011","REQ-012"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-010","AC-011","AC-012","DEC-008","DEC-009","DEC-010","DEC-011","DISC-010","DISC-011","DISC-012","DISC-013","REQ-010","REQ-011","REQ-012"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"bdbdbee77e0d8b0d4919ef8908b3886b7857382e71f8765162ab88c437b77f97","event_type":"reconcile","event_version":1,"open_decisions":["後續：你個人設定裡現有的 ask-matt 提醒怎麼處理；無人互動的安裝要不要問；working-backwards 結束時是否列出「寫成文件」。"],"previous_event_hash":"dc73952bce6c91b349971d64f9b539f6cf69862d89b58a1952a3a4572a317ddf","previous_snapshot_hash":"cb6176e4367efec7f76891627f3a19a0c4a25652c643278303b006ac9d57f7f2","recorded_at":"2026-12-14T07:53:01.416692+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":18,"snapshot_hash":"1f777ad24a6ad1c1684c71325a991c026919d4a83e6de91989691c22fc9c2a4c","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"014f2af48addc77a68bbe7da902c1ecc0ba45a4b7a895bbae95ec8e4e1c1f825","event_type":"reconcile","event_version":1,"open_decisions":["後續：你個人設定裡現有的 ask-matt 提醒怎麼處理；無人互動的安裝要不要問；working-backwards 結束時是否列出「寫成文件」。","Q-007@19"],"previous_event_hash":"bdbdbee77e0d8b0d4919ef8908b3886b7857382e71f8765162ab88c437b77f97","previous_snapshot_hash":"1f777ad24a6ad1c1684c71325a991c026919d4a83e6de91989691c22fc9c2a4c","recorded_at":"2026-12-14T07:53:10.088837+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":19,"snapshot_hash":"a8b98a8c083901f0c013ecb5ea250f4ccd82fe7c8b3dab841878ba0dc67e11f4","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"89c788200ad2f34f368803624fafa163ce0eea71188d612ffdc7adb48827ed60","event_type":"reconcile","event_version":1,"open_decisions":["後續：你個人設定裡現有的 ask-matt 提醒怎麼處理；無人互動的安裝要不要問；working-backwards 結束時是否列出「寫成文件」。","Q-007@20"],"previous_event_hash":"014f2af48addc77a68bbe7da902c1ecc0ba45a4b7a895bbae95ec8e4e1c1f825","previous_snapshot_hash":"a8b98a8c083901f0c013ecb5ea250f4ccd82fe7c8b3dab841878ba0dc67e11f4","recorded_at":"2026-12-14T07:57:09.658080+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":20,"snapshot_hash":"35870a3a7db731b55863d60166c10781187f46aa1963308c06c83d7521d0d1e3","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-013","AC-014","DEC-012","DEC-013","DISC-014","DISC-015","REQ-013","REQ-014"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-013","AC-014","DEC-012","DEC-013","DISC-014","DISC-015","REQ-013","REQ-014"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"eb61076751c2083f431dd6fa3a7e7a65286ca4bf47365e14682178ba898e597e","event_type":"reconcile","event_version":1,"open_decisions":["後續：無人互動的安裝要不要問；working-backwards 結束時是否列出「寫成文件」。"],"previous_event_hash":"89c788200ad2f34f368803624fafa163ce0eea71188d612ffdc7adb48827ed60","previous_snapshot_hash":"35870a3a7db731b55863d60166c10781187f46aa1963308c06c83d7521d0d1e3","recorded_at":"2026-12-14T07:58:34.257631+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":21,"snapshot_hash":"be5e33247dbc9e5590e01ada150fd5bb34de5e12be3d456a42a14740252ed71c","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f2cc160ebf94c08264b789fb3267f5385f0ddddfa0337c1b22ddf7d1dea401cd","event_type":"reconcile","event_version":1,"open_decisions":["後續：無人互動的安裝要不要問；working-backwards 結束時是否列出「寫成文件」。","Q-008@22"],"previous_event_hash":"eb61076751c2083f431dd6fa3a7e7a65286ca4bf47365e14682178ba898e597e","previous_snapshot_hash":"be5e33247dbc9e5590e01ada150fd5bb34de5e12be3d456a42a14740252ed71c","recorded_at":"2026-12-14T07:58:41.593641+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":22,"snapshot_hash":"c663839b430b3a83b3255eb863f1f2e4b4c97cbc357f61c6a2f16dd603e47853","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-015","DEC-014","DISC-016","REQ-015"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-015","DEC-014","DISC-016","REQ-015"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"eb97f0dfaa22729c83271480272ed289964f744acbdbcb3e67f013afe4c3eb6d","event_type":"reconcile","event_version":1,"open_decisions":["後續：working-backwards 結束時是否列出「寫成文件（doc-coauthoring）」。"],"previous_event_hash":"f2cc160ebf94c08264b789fb3267f5385f0ddddfa0337c1b22ddf7d1dea401cd","previous_snapshot_hash":"c663839b430b3a83b3255eb863f1f2e4b4c97cbc357f61c6a2f16dd603e47853","recorded_at":"2026-12-14T08:00:58.269349+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":23,"snapshot_hash":"dc70fbc24037cf3cb865275bd886f9c06bab92f463ff23b1f757b3af28424834","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"95b3594894a4c18ce35079d61b5288da72a0228c27c57581af4348bbc5aa1b5e","event_type":"reconcile","event_version":1,"open_decisions":["後續：working-backwards 結束時是否列出「寫成文件（doc-coauthoring）」。","Q-009@24"],"previous_event_hash":"eb97f0dfaa22729c83271480272ed289964f744acbdbcb3e67f013afe4c3eb6d","previous_snapshot_hash":"dc70fbc24037cf3cb865275bd886f9c06bab92f463ff23b1f757b3af28424834","recorded_at":"2026-12-14T08:00:59.373793+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":24,"snapshot_hash":"eaacb5b5170f67ec6d4acd11bd6f8b87fb20933f4ed15d643bc9df208eeb3714","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-001","AC-016","DEC-015","DISC-017","REQ-016"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":["AC-001"],"added_ids":["AC-016","DEC-015","DISC-017","REQ-016"],"changed_ids":["AC-001"],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f017864826a64331303e8716b587c7300c4c7f94ac00a66f4aecc80ed6775337","event_type":"reconcile","event_version":1,"open_decisions":["無。"],"previous_event_hash":"95b3594894a4c18ce35079d61b5288da72a0228c27c57581af4348bbc5aa1b5e","previous_snapshot_hash":"eaacb5b5170f67ec6d4acd11bd6f8b87fb20933f4ed15d643bc9df208eeb3714","recorded_at":"2026-12-14T08:08:39.949272+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":25,"snapshot_hash":"ce4b27d403c3a0719f1df55d0aa00176108a869ae465c0ee16e211e777a077cd","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"f40453e383fb64977048fb2de79c5c197b782a73af4dff56cdc005a589a2623a","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"f017864826a64331303e8716b587c7300c4c7f94ac00a66f4aecc80ed6775337","previous_snapshot_hash":"ce4b27d403c3a0719f1df55d0aa00176108a869ae465c0ee16e211e777a077cd","recorded_at":"2026-12-14T08:08:48.682251+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":26,"snapshot_hash":"75595071fa3fe8e135600c39b0df3be0b7dc79ea1c6238b857fd142dda475796","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["DISC-018"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DISC-018"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"d7b7676c1820c66776ebb59c62320c3034500b8840adef3494e520127969343b","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"f40453e383fb64977048fb2de79c5c197b782a73af4dff56cdc005a589a2623a","previous_snapshot_hash":"75595071fa3fe8e135600c39b0df3be0b7dc79ea1c6238b857fd142dda475796","recorded_at":"2026-12-14T08:14:34.020839+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":27,"snapshot_hash":"a7f9e3dc0b6a45fea5ee9d7ddfc0f0a23ab5adaa41b70f3d2554cd07f9afd3e2","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"6bc736453f7b229057dc13c78c458e8843db7985f6c08139270d45c4357624e5","event_type":"reconcile","event_version":1,"open_decisions":["Q-010@28"],"previous_event_hash":"d7b7676c1820c66776ebb59c62320c3034500b8840adef3494e520127969343b","previous_snapshot_hash":"a7f9e3dc0b6a45fea5ee9d7ddfc0f0a23ab5adaa41b70f3d2554cd07f9afd3e2","recorded_at":"2026-12-14T08:14:35.112054+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":28,"snapshot_hash":"b26a79fd184d727fbc0d7e96cac3667a63c36585d2233a54364e1e346e93e8e5","verdict":"BLOCKED","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":["AC-017","DEC-016","DISC-019","REQ-017"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-017","DEC-016","DISC-019","REQ-017"],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"dd63c82a7e0740e85fbba347c86d234136d49e0e70f5091a3a1100a4c535ce48","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"6bc736453f7b229057dc13c78c458e8843db7985f6c08139270d45c4357624e5","previous_snapshot_hash":"b26a79fd184d727fbc0d7e96cac3667a63c36585d2233a54364e1e346e93e8e5","recorded_at":"2026-12-14T08:21:02.896503+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"depends_on","source":"REQ-017","target":"DEC-016"},{"relation":"supersedes","source":"DEC-016","target":"DEC-008"},{"relation":"supersedes","source":"REQ-017","target":"REQ-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":29,"snapshot_hash":"98ad9551b1c7ceb9612626c8677d4bce7356ad6346a87a31e41d92e4cfe9a06e","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"b7be58c3d78684971a91360ac1195e1eb55bd56fd61c8355e63b4584da3a8d11","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"dd63c82a7e0740e85fbba347c86d234136d49e0e70f5091a3a1100a4c535ce48","previous_snapshot_hash":"98ad9551b1c7ceb9612626c8677d4bce7356ad6346a87a31e41d92e4cfe9a06e","recorded_at":"2026-12-14T08:23:21.814413+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"depends_on","source":"REQ-017","target":"DEC-016"},{"relation":"supersedes","source":"DEC-016","target":"DEC-008"},{"relation":"supersedes","source":"REQ-017","target":"REQ-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":30,"snapshot_hash":"5a53bd3e10f44e443c0b6b1f676fbebdecbfef359be2e4ca328b6153c187de04","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"afe941179b7c556b985453de1719dbd4b73e10881e5053f061ee0a28d5919aea","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"b7be58c3d78684971a91360ac1195e1eb55bd56fd61c8355e63b4584da3a8d11","previous_snapshot_hash":"5a53bd3e10f44e443c0b6b1f676fbebdecbfef359be2e4ca328b6153c187de04","recorded_at":"2026-12-14T08:40:45.578630+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"depends_on","source":"REQ-017","target":"DEC-016"},{"relation":"supersedes","source":"DEC-016","target":"DEC-008"},{"relation":"supersedes","source":"REQ-017","target":"REQ-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":31,"snapshot_hash":"f31b5b73b03947d19b5a4e3d28b97c7b92cf0938cf9c0498baf93fc7a11d1939","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"3fb21c3970a32346c8083b8bccc97254f3b5d211296cccebceb157fc4e62fdf3","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"afe941179b7c556b985453de1719dbd4b73e10881e5053f061ee0a28d5919aea","previous_snapshot_hash":"f31b5b73b03947d19b5a4e3d28b97c7b92cf0938cf9c0498baf93fc7a11d1939","recorded_at":"2026-12-14T08:41:23.054584+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"depends_on","source":"REQ-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-005","target":"DEC-004"},{"relation":"depends_on","source":"REQ-006","target":"DEC-005"},{"relation":"depends_on","source":"REQ-007","target":"DEC-006"},{"relation":"depends_on","source":"REQ-008","target":"DEC-007"},{"relation":"depends_on","source":"REQ-009","target":"DEC-007"},{"relation":"depends_on","source":"REQ-010","target":"DEC-009"},{"relation":"refines","source":"REQ-010","target":"REQ-008"},{"relation":"depends_on","source":"REQ-011","target":"DEC-008"},{"relation":"depends_on","source":"REQ-012","target":"DEC-010"},{"relation":"depends_on","source":"REQ-012","target":"DEC-011"},{"relation":"depends_on","source":"REQ-013","target":"DEC-012"},{"relation":"supersedes","source":"DEC-012","target":"DEC-009"},{"relation":"supersedes","source":"REQ-013","target":"REQ-010"},{"relation":"depends_on","source":"REQ-014","target":"DEC-013"},{"relation":"depends_on","source":"REQ-015","target":"DEC-014"},{"relation":"depends_on","source":"REQ-016","target":"DEC-015"},{"relation":"depends_on","source":"REQ-017","target":"DEC-016"},{"relation":"supersedes","source":"DEC-016","target":"DEC-008"},{"relation":"supersedes","source":"REQ-017","target":"REQ-011"},{"relation":"supersedes","source":"DEC-006","target":"DEC-001"},{"relation":"supersedes","source":"REQ-007","target":"REQ-001"}],"revision":32,"snapshot_hash":"945828f5213645b085be5f21841c346dee7a915a5cb7c61f6c8a8fb7c33f1326","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"095e5d22695c4cc2bfd03c03bb7bf46b","event_hash":"0dd6a453659e398d2223a2efaa91c6106fec0c3becc7e0b1d58041520107527f","event_type":"materialize","event_version":1,"open_decisions":[],"previous_event_hash":"3fb21c3970a32346c8083b8bccc97254f3b5d211296cccebceb157fc4e62fdf3","previous_snapshot_hash":"945828f5213645b085be5f21841c346dee7a915a5cb7c61f6c8a8fb7c33f1326","recorded_at":"2026-12-14T08:41:27.668494+00:00","relationships":[],"revision":32,"snapshot_hash":"e5e0962536d4612e19b8b3988610d51cb699405e3b21c49fb8ebb4be8b8e08e1","verdict":"PASS","working_id":"WORKING-SPEC-65c9e463d372-working-backwards-doc-handoff"}
```
<!-- spec-audit:end -->
