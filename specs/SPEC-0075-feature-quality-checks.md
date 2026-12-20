---
spec_version: 1
spec_id: SPEC-0075
revision: 33
status: confirmed
change_set: feature-quality-checks
working_id: WORKING-SPEC-7856afbce97b-feature-quality-checks
task_ref: feature-quality-checks
branch_ref: main
---

# 用技能討論專案時，每次新增功能都要求功能測試、Lint 與 Typecheck

## Problem

使用者希望：用 governed-engineering-skills 討論任何目標專案（例如 e84-spec-0001 韌體、e84_setup C#）時，每次新增功能，流程都要求功能測試，並在該專案加入與執行 Lint、Typecheck。

已查證的事實：

- e84-spec-0001 與 e84_setup 都沒有 CI（沒有 `.github/workflows`）。過去對話中的 Lint／Typecheck 是 agent 在本機臨時執行：韌體用 WSL 的 cppcheck 與 arm-none-eabi-gcc `-fsyntax-only -Wall -Wextra -Wconversion…`；C# 用 `dotnet build`（`Nullable`、`TreatWarningsAsErrors`）、`-p:AnalysisLevel=latest-recommended -p:EnforceCodeStyleInBuild=true` 與 `dotnet format --verify-no-changes`。這些指令沒有記錄在專案裡。
- 現有技能：`implement` 會找出並執行專案「已有」的檢查（typecheck、tests、format）；`retro` 把沒有 lint／typecheck／test 的 repo 列為發現；`formatter-governance` 管格式；`clarify-improvement-proposals` 要求每個驗收條件對應驗證方法。沒有技能在專案缺少 Lint／Typecheck 時要求補上，也沒有要求每個新功能都有功能測試的固定關卡。

客戶（Q-001）：使用技能開發 e84 等專案的開發者本人，以及接手或一起維護這些專案的其他工程師。

主要客戶（Q-002）：用技能開發專案的開發者本人；接手的工程師為次要客戶。

新聞稿標題：用技能開發任何專案時，每個新功能交付前都自動跑完功能測試、Lint、Typecheck，不用再自己記指令或事後補。

成功標準：
- 適用於任何專案與語言，不限 e84。
- 每個新功能交付前，功能測試、Lint、Typecheck 三項都已執行並有結果。
- 開發者不需要自己記指令或在交付後補做。

痛點（Q-003）：常遇到、很痛。功能交付後才發現沒有測試或有大量警告，需要回頭補，已發生多次。

FAQ 已完成，見 Discussion Context；往回推的計畫與工程方案見 Solution。

## Solution

往回推的計畫（從成功那一刻往回）：

- 成功：用技能在任何專案交付新功能時，交付報告列出功能測試、Lint、Typecheck 的實際指令與結果；skills repo 的自動測試確保這道關卡存在；新版外掛已發佈。
- 要先有：新版本發佈（minor changeset、Version PR）。
- 要先有：skills repo 的合約測試，檢查交付流程含三項檢查、兩個詢問與報告格式。
- 要先有：修改交付相關技能的文字（交付關卡、缺檢查時加入並記錄指令、既有警告與硬體的詢問、每個新功能至少一個自動化測試、交付報告格式）與其文件頁。
- 要先有：工程細節定案（交給 ask-matt）：要改哪些技能與檔案、各語言預設的 Lint／Typecheck 工具與指令記錄位置、與 formatter-governance、verification-ladder、validate-on-device 的分工。

時間順序：

1. ask-matt 定案工程細節。
2. 修改技能與文件頁。
3. 新增 skills repo 合約測試。
4. changeset 與 Version PR，發佈新版。
5. 在一個實際專案（例如 e84_setup）新增一個功能，確認交付報告含三項結果。

工程方案（ask-matt 定案）：

- 新增 `governed-engineering-skills/skills/engineering/delivery-quality-gate/`：`SKILL.md`（model-invoked）、`agents/openai.yaml`，以及參考檔 `references/tool-defaults.md`（REQ-008 預設工具表）與 `references/delivery-report.md`（REQ-006／REQ-012 四項報告格式）。
- `SKILL.md` 規則：適用所有改到程式的交付（REQ-011）；先沿用專案既有檢查，沒有就依預設表加入專案建置系統或 `scripts/check` 並寫進 README（REQ-002、REQ-010）；工具未安裝時列出安裝指令、徵得同意後代裝，失敗明確回報並標 BLOCKED（REQ-009）；有既有警告時每次詢問全部修完或只修改到的檔案，不使用基準線（REQ-003、REQ-005）；專案涉及硬體時每次詢問是否有硬體，有則以 validate-on-device 實機驗證（REQ-004、REQ-005）；每個改動至少一個自動化測試、整套通過（REQ-004、REQ-011）；報告列功能測試、Lint、Typecheck、格式四項的實際指令與結果，缺一項不得宣告完成（REQ-006、REQ-012）。
- `implement` 與 `implement-spec` 的 `SKILL.md` 在宣告完成前呼叫 `delivery-quality-gate`；`implement` 原有的 typecheck 句子改為引用此關卡。
- 登記與文件：見 REQ-013；新增 `docs/engineering/delivery-quality-gate.md`。
- 合約測試：新增 `tests/flows/plugin-integration/plugin/test_delivery_quality_gate.py`，讀取技能文字確認每條規則存在、implement 與 implement-spec 呼叫此關卡、登記完整。
- 發佈：`plugins/governed-engineering-skills/.changeset/` 加 minor changeset 與 `release-intent.json`。
- 實際驗證（AC-008）需要另一個專案的 SPEC 與授權，不在本次 repo 變更內；本 SPEC 以 PR 合併與發佈為交付完成，AC-008 於新版安裝後在實際專案執行。

## User Stories

- 使用者用技能在任何專案新增功能時，交付前一定有功能測試、Lint 與 Typecheck 的結果。

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | 用技能在任何專案新增功能時，交付前必須執行功能測試、Lint 與 Typecheck 並回報結果；具體機制待決定。 |
| REQ-002 | 目標專案缺少 Lint／Typecheck 設定時，技能在該專案加入並記錄可重複執行的檢查指令，之後每次交付都執行同一組指令。 |
| REQ-003 | 檢查發現既有警告時，技能先詢問使用者選擇「全部修完才交付」或「只檢查並修乾淨這次改到的檔案」，依選擇判定通過；不使用基準線放行舊問題。 |
| REQ-004 | 每個新功能至少有一個自動化測試驗證其對外行為，交付前整套測試全部通過；技能詢問使用者是否有硬體，有硬體時牽涉硬體的功能另需以 validate-on-device 實機驗證，沒有硬體時只做自動化測試。 |
| REQ-005 | REQ-003 與 REQ-004 的詢問在每個新功能都重新進行、不沿用上次答案；專案不與硬體交握也不需要硬體時，不詢問硬體題；沒有既有警告時，不詢問既有警告題。 |
| REQ-006 | 每次交付報告列出功能測試、Lint、Typecheck 的實際指令與結果，缺任一項不得宣告完成；skills repo 以自動測試確認交付流程包含這道關卡。 |
| REQ-007 | 新增 engineering 技能 feature-quality-gate（暫名），承載 REQ-002～REQ-006 的規則、各語言預設工具表與交付報告格式；implement 與 implement-spec 在交付前呼叫它；登記於 README、.claude-plugin/plugin.json、bucket README 與 docs/engineering 文件頁，並有自己的合約測試。 |
| REQ-008 | 專案已有 Lint／Typecheck 設定時優先沿用；沒有時依預設表：Python（ruff、mypy）、C#（dotnet format；dotnet build 加 AnalysisLevel=latest-recommended、EnforceCodeStyleInBuild）、C/C++ 韌體（cppcheck；gcc -fsyntax-only -Wall -Wextra 等嚴格警告）、TypeScript/JavaScript（eslint；tsc --noEmit）；表外語言先找專案現有工具，找不到就詢問使用者。 |
| REQ-009 | 檢查工具未安裝時，技能列出要執行的安裝指令並徵得使用者同意後代為安裝（pip、winget、WSL apt 等）；安裝失敗時明確回報失敗的指令與錯誤訊息，該項標為 BLOCKED，不得宣告完成；使用者不同意時同樣標為 BLOCKED。 |
| REQ-010 | 檢查指令寫進專案現有的建置系統（Makefile 目標、package.json scripts、pyproject、Directory.Build.props 等）；專案沒有建置系統時在根目錄建 scripts/check；並在專案 README 寫明如何執行。 |
| REQ-011 | 關卡適用於所有改到程式的交付（新功能、修 bug、重構）；修 bug 的功能測試為能重現該 bug 的自動化測試；重構以既有測試整套通過為功能測試。 |
| REQ-012 | 格式檢查仍由 formatter-governance 負責；feature-quality-gate 的交付報告列出功能測試、Lint、Typecheck 與格式（取自 formatter-governance）四項結果。 |
| REQ-013 | 技能正式名稱為 delivery-quality-gate（取代暫名 feature-quality-gate），為 model-invoked 的 engineering 技能；登記於 README.md、skills/engineering/README.md、.claude-plugin/plugin.json、distribution/skill-compatibility.json、validate_integration.py、docs/engineering/delivery-quality-gate.md 與 .github/validation/layout.yaml；ask-matt 的路由說明提到它；以 minor changeset 發佈。 |

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 待決定：主要客戶與成功樣貌。 |
| DEC-002 | 主要客戶為用技能開發專案的開發者；成功樣貌為任何專案的每個新功能交付前都已跑完功能測試、Lint、Typecheck（Q-002）。 |
| DEC-003 | 專案缺少檢查時，把檢查指令加進專案並記錄（例如 scripts/check 或建置設定），不只在本機臨時執行（Q-004）。 |
| DEC-004 | 有既有警告時不使用基準線；詢問使用者要先全部修完，或只檢查並修乾淨改到的檔案（Q-005）。 |
| DEC-005 | 功能測試：每個新功能至少一個自動化測試且整套通過；詢問使用者是否有硬體，有硬體時再加實機驗證（Q-006）。 |
| DEC-006 | 每個新功能都重新詢問；專案不涉及硬體時跳過硬體題（Q-007）。 |
| DEC-007 | 成功以交付報告的三項結果與技能本身的合約測試衡量（Q-008）。 |
| DEC-008 | 交付關卡做成獨立技能 feature-quality-gate（暫名），implement 與 implement-spec 交付前呼叫（Q-010）。 |
| DEC-009 | 預設工具表涵蓋 Python、C#、C/C++ 韌體、TypeScript/JavaScript；專案設定優先（Q-011）。 |
| DEC-010 | 工具未安裝時徵得同意後代為安裝，失敗必須明確回報（Q-012）。 |
| DEC-011 | 檢查指令記錄在專案現有建置系統，沒有時建 scripts/check，README 說明（Q-013）。 |
| DEC-012 | 所有改到程式的交付都跑關卡（Q-014）。 |
| DEC-013 | 格式由 formatter-governance 負責，交付報告列為第四項（Q-015）。 |
| DEC-014 | 技能名稱為 delivery-quality-gate（Q-016）。 |

## Discussion Context

### DISC-001: 任務來源與討論方式

- **Situation:** 使用者看到 e84 兩個專案曾執行 Lint／Typecheck，詢問方法後說明需求。
- **Question:** 這次討論要用哪個技能？
- **Options and tradeoffs:** (1) working-backwards：先釐清客戶與成功樣貌；(2) ask-matt：直接進工程規格；(3) doc-coauthoring：寫文件。
- **User answer:** `working-backwards`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001, DEC-001, AC-001.

### DISC-002: 客戶

- **Situation:** working-backwards 第一步，確認誰最受影響。
- **Question:** 誰最會因為「每次新增功能都要求功能測試、Lint、Typecheck」而受影響？（可複選）
- **Options and tradeoffs:** (1) 你自己：用技能開發 e84 等專案的開發者；(2) 接手或一起維護這些專案的其他工程師；(3) 產品的最終使用者：設備現場或操作員；(4) 其他安裝 governed-engineering-skills 外掛的使用者。
- **User answer:** `你自己和接手的工程師`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001, DEC-001, AC-001.

### DISC-003: 新聞稿標題與主要客戶

- **Situation:** working-backwards 第二步，從兩位客戶的標題中選出主角。
- **Question:** 哪個新聞稿標題最像你想要的結果？被選中的客戶是主角。
- **Options and tradeoffs:** (1) 開發者為主角：用技能開發 e84 時，每個新功能交付前自動跑完功能測試、Lint、Typecheck，不用再自己記指令或事後補；(2) 接手工程師為主角：接手專案的工程師一拿到 repo，就有記錄在專案裡的一條指令跑完 Lint、Typecheck 與功能測試，每個功能都有測試保護；(3) 兩個都不像，我自己描述成功的樣子。
- **User answer:** `開發者為主角；採用，但不只e84專案，任何專案都要跑完功能測試、Lint、Typecheck`
- **Explicit rationale:** 範圍不限 e84，任何專案都適用。
- **Resulting impact:** REQ-001, DEC-002, AC-001.

### DISC-004: 痛點

- **Situation:** working-backwards 第三步，確認客戶目前的實際情況。
- **Question:** 現在開發新功能時，缺少功能測試、Lint、Typecheck 的實際情況是？
- **Options and tradeoffs:** (1) 常遇到、很痛：功能交付後才發現沒測試或有一堆警告，要回頭補，已經發生過好幾次；(2) 偶爾遇到：有時記得要求跑、有時忘了，每次結果不一致；(3) 很少遇到：通常都有跑，只是要自己記得提醒；(4) 沒遇過，只是預防
- **User answer:** `常遇到、很痛`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001, DEC-002, AC-001.

### DISC-005: 專案缺少檢查工具時

- **Situation:** FAQ：e84 等專案的 Lint／Typecheck 指令只存在過去的對話，專案本身沒有記錄。
- **Question:** FAQ：目標專案還沒有 Lint／Typecheck 設定或工具時（例如 e84 的指令只存在過去的對話裡），技能該怎麼做？
- **Options and tradeoffs:** (1) 在專案裡加入並記錄檢查指令（例如 scripts/check 或建置設定），之後每次都跑同一條；代價：第一次會冒出大量既有警告，且會改到專案檔案；(2) 只在本機臨時跑，不改專案；代價：接手的人看不到，每次都要重找指令，結果不一致；(3) 每個專案第一次遇到時停下來問你要不要加；代價：多一次確認，忘了回答就沒有檢查
- **User answer:** `加進專案並記錄`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-002, DEC-003, AC-001.

### DISC-006: 既有警告

- **Situation:** FAQ：第一次加入 Lint／Typecheck 時常冒出大量既有警告（e84_setup 加嚴分析 87 筆、格式 317 筆）。
- **Question:** FAQ：第一次加入 Lint／Typecheck 時冒出大量既有警告（例如 e84_setup 加嚴分析 87 筆、格式 317 筆），新功能要怎麼算通過？
- **Options and tradeoffs:** (1) 記錄目前的警告當基準線，只擋新增的問題；代價：舊問題會一直留著，要另外安排清理；(2) 先把既有警告全部修完，才能交付新功能；代價：第一次很花時間，可能動到大量舊程式；(3) 只檢查這次改到的檔案，改到的舊檔要連帶修乾淨；代價：每次範圍不固定，小改動可能被拖成大清理
- **User answer:** `2+3。先詢問使用者，要執行2，還是3`
- **Explicit rationale:** 不採用基準線；由使用者在當下決定全部修完或只修改到的檔案。
- **Resulting impact:** REQ-003, DEC-004, AC-001.

### DISC-007: 功能測試的程度

- **Situation:** FAQ：定義「功能測試」通過的標準。
- **Question:** FAQ：「功能測試」要做到什麼程度才算通過？
- **Options and tradeoffs:** (1) 每個新功能至少一個自動化測試，驗證它對外的行為，交付前整套測試全部通過；代價：沒有測試架構的專案（例如韌體）要先建好主機端測試環境；(2) 自動化測試之外，牽涉硬體的功能還要實機驗證（validate-on-device）；代價：需要人操作設備，交付變慢；(3) 能寫自動化測試就寫，寫不了就列出手動測試步驟讓你確認；代價：手動步驟容易被跳過，接手的人難以重現
- **User answer:** `1+2。可以問使用者是否有硬體，如果沒有就執行1，有硬體就要1+2`
- **Explicit rationale:** 依使用者是否有硬體決定是否加做實機驗證。
- **Resulting impact:** REQ-004, DEC-005, AC-001.

### DISC-008: 詢問頻率

- **Situation:** FAQ：REQ-003 的既有警告處理方式與 REQ-004 的硬體有無都需要詢問使用者。
- **Question:** FAQ：「既有警告要全部修完或只修改到的檔案」和「有沒有硬體」這兩個問題，多久問一次？
- **Options and tradeoffs:** (1) 每個專案第一次問，答案記錄在專案裡，之後沿用，你想改時再說；代價：情況變了（例如這次手邊沒設備）要記得主動告訴技能；(2) 每個新功能都重新問一次；代價：每次交付前多兩題，比較煩；(3) 既有警告的處理方式記錄在專案裡沿用，有沒有硬體每個新功能都問；代價：每次多一題，但不會在沒設備時卡住
- **User answer:** `每個新功能都重新問一次，採用；如果這個專案沒有跟硬體交握或是需要硬體就不需要問`
- **Explicit rationale:** 專案不與硬體交握、也不需要硬體時，不問硬體題。
- **Resulting impact:** REQ-005, DEC-006, AC-001.

### DISC-009: 成功的衡量方式

- **Situation:** FAQ：確認如何客觀驗證成功。
- **Question:** FAQ：怎麼確認這件事真的成功了？
- **Options and tradeoffs:** (1) 每次交付報告都硬性列出功能測試、Lint、Typecheck 的實際指令與結果，缺一項技能就不能宣告完成；代價：報告變長，但可以客觀檢查；(2) 第一項之外，再替技能本身寫自動測試，確認流程裡真的有這個關卡、改技能時不會被拿掉；代價：要在 skills repo 多寫測試；(3) 以實際使用感受為準：接下來幾個功能不再需要事後補測試或警告；代價：主觀、無法自動檢查
- **User answer:** `做到第 1 項，另外再替技能本身寫自動測試，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-006, DEC-007, AC-001.

### DISC-010: 交接

- **Situation:** working-backwards 第七步：計畫會改到技能與 repo。
- **Question:** 計畫會改到技能與 repo，接下來怎麼做？
- **Options and tradeoffs:** (1) 交給 ask-matt，沿用同一份 SPEC，從工程細節繼續；(2) 交給 doc-coauthoring 寫成文件；(3) 先停在這裡，SPEC 維持 working 當作待辦；(4) 繼續用 working-backwards 討論，還有想問的 FAQ
- **User answer:** `交給 ask-matt：沿用同一份 SPEC，接著討論工程細節。採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001, DEC-007, AC-001.

### DISC-011: 關卡放置位置

- **Situation:** 已查證：implement 只寫「Run typechecking regularly, single test files regularly, and the full test suite once at the end」，沒有 Lint、缺檢查時補上與交付報告要求；implement-spec 由子代理逐 ticket 執行 implement；formatter-governance 只管格式；test_formatter_governance.py 等合約測試直接讀 SKILL.md 文字。
- **Question:** 交付前的功能測試／Lint／Typecheck 關卡要放在哪裡？
- **Options and tradeoffs:** (1) 新增一個獨立技能（例如 feature-quality-gate），implement 與 implement-spec 在交付前呼叫它；各語言預設工具表與詢問規則放在它的參考檔，並有自己的合約測試；代價：多一個技能要維護、要登記到 README／plugin.json／文件頁；(2) 直接在 implement 的 SKILL.md 加一節交付關卡；implement-spec 的子代理也走 implement 所以涵蓋；代價：implement 變更長，單獨使用 tdd 等其他路徑不會經過這道關卡；(3) 擴充現有的 formatter-governance，讓它同時負責格式、Lint 與 Typecheck；代價：它的職責與現有合約測試要大改，名稱也不再貼切
- **User answer:** `新增一個獨立技能（暫名 feature-quality-gate），implement 和 implement-spec 在交付前呼叫它，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-007, DEC-008, AC-001.

### DISC-012: 各語言預設工具表

- **Situation:** feature-quality-gate 需要在專案沒有設定時選擇預設工具；專案已有設定時一律優先沿用。
- **Question:** 各語言預設的 Lint／Typecheck 工具表要涵蓋哪些？（專案已有設定時一律優先沿用專案的）
- **Options and tradeoffs:** (1) 放四種：Python（ruff、mypy）、C#（dotnet build 加嚴分析、dotnet format）、C/C++ 韌體（cppcheck、gcc 嚴格警告 -fsyntax-only）、TypeScript/JavaScript（eslint、tsc --noEmit）；表外語言由技能找專案現有工具，找不到就問你；代價：表要維護，工具版本變動時要更新；(2) 只放 e84 用過的兩種（C#、C 韌體），其他語言遇到再補；代價：第一次碰到新語言時每次都要問你；(3) 不放預設表，每個專案都問你要用哪些工具；代價：每個專案第一次交付前都要多回答一題
- **User answer:** `放四種語言，清單外的語言，技能會先找專案裡現有的工具，找不到再問你，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-008, DEC-009, AC-001.

### DISC-013: 檢查工具未安裝

- **Situation:** 預設工具（例如 ruff、cppcheck）可能不在使用者電腦上。
- **Question:** 檢查工具沒安裝時（例如電腦上沒有 ruff 或 cppcheck），技能該怎麼做？
- **Options and tradeoffs:** (1) 停下來列出安裝指令請你自己裝，裝好再跑；這期間該項在報告標 BLOCKED，不能宣告完成；代價：要等你動手；(2) 先問你同意，再由技能代為安裝到電腦（pip、winget、WSL apt 等）；代價：會改到你的電腦環境，每台電腦裝法不同；(3) 把工具寫進專案的開發相依檔（例如 requirements-dev.txt、dotnet tool manifest、package.json devDependencies），由技能裝在專案內；代價：會改專案相依檔，C/C++ 的 cppcheck 這類工具無法這樣裝
- **User answer:** `先問你同意，再由技能代為安裝到電腦上，採用。失敗要講出來。`
- **Explicit rationale:** 安裝失敗必須明確告知。
- **Resulting impact:** REQ-009, DEC-010, AC-001.

### DISC-014: 檢查指令的記錄位置

- **Situation:** DEC-003 要求把檢查指令加進專案並記錄。
- **Question:** 檢查指令要記錄在專案的哪裡？
- **Options and tradeoffs:** (1) 寫進專案現有的建置系統（Makefile 目標、package.json scripts、pyproject、Directory.Build.props 等），沒有建置系統時才在專案根目錄建 scripts/check；代價：每個專案的位置不一樣，要靠 README 說明；(2) 每個專案一律在根目錄建 scripts/check.sh 與 scripts/check.ps1，一條指令跑完 Lint、Typecheck、測試；代價：要維護兩個平台的腳本，可能與專案原有建置方式重複；(3) 寫進這套技能的 validation/ 驗證定義，由 verification-ladder 執行；代價：接手的工程師若不用這套技能，不知道怎麼跑
- **User answer:** `寫進專案原本的建置系統，專案沒有建置系統時才在根目錄建 scripts/check，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-010, DEC-011, AC-001.

### DISC-015: 關卡適用範圍

- **Situation:** 原需求以「新增功能」描述，需確認修 bug 與重構是否適用。
- **Question:** 這道關卡只在「新增功能」時跑，還是所有改程式的交付都要跑？
- **Options and tradeoffs:** (1) 所有改到程式的交付都要跑（新功能、修 bug、重構）；修 bug 時的功能測試是重現該 bug 的測試；代價：小修改也要跑完整三項；(2) 只有新增功能時跑，修 bug 與重構照現有流程；代價：修 bug 時可能又出現沒測試或有警告的情況；(3) 新增功能跑全部三項；修 bug 與重構只跑 Lint 與 Typecheck，不強制新增測試；代價：bug 可能沒有測試保護而再次發生
- **User answer:** `所有改程式都跑`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-011, DEC-012, AC-001.

### DISC-016: 與 formatter-governance 的分工

- **Situation:** 已查證：formatter-governance 為本 fork 新增（SPEC-0016），上游 mattpocock/skills 沒有；它在實作前選擇並檢查格式工具。
- **Question:** 現有的 formatter-governance 已負責格式檢查，新關卡和它怎麼分工？
- **Options and tradeoffs:** (1) 各管各的：格式仍由 formatter-governance 負責，新關卡的交付報告把它的格式檢查結果列為第四項；代價：報告變成四項；(2) 格式不放進這道關卡，報告只列功能測試、Lint、Typecheck 三項；代價：格式結果要另外找；(3) 把交付前的格式檢查也收進新關卡，formatter-governance 只保留實作前選擇格式工具；代價：要改 formatter-governance 與它的合約測試
- **User answer:** `各管各的：格式還是交給 formatter-governance 負責，新關卡的交付報告再把它的格式檢查結果列成第四項，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-012, DEC-013, AC-001.

### DISC-017: 技能名稱

- **Situation:** Q-014 決定修 bug 與重構也適用，暫名 feature-quality-gate 只描述功能。已查證新增技能需登記於 README.md、skills/engineering/README.md、.claude-plugin/plugin.json、distribution/skill-compatibility.json、plugins/governed-engineering-skills/scripts/validate_integration.py、docs/engineering/<name>.md 與根目錄 .github/validation/layout.yaml。
- **Question:** 新技能的正式名稱？
- **Options and tradeoffs:** (1) delivery-quality-gate：強調交付前的品質關卡，涵蓋新功能、修 bug、重構；(2) feature-quality-gate：沿用暫名；代價：名稱只說功能，但實際也套用到修 bug 與重構；(3) quality-checks：短、直白；代價：看不出是交付前的強制關卡
- **User answer:** `delivery-quality-gate：意思是「交付前的品質關卡」，新功能、修 bug、重構都涵蓋得到，採用`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-013, DEC-014, AC-001.

## Acceptance Criteria

| ID | Requirements | Criterion | Validation Method | Evidence |
|---|---|---|---|---|
| AC-001 | REQ-001, REQ-007, REQ-013 | 技能 `delivery-quality-gate` 存在並完成全部登記；`implement` 與 `implement-spec` 在宣告完成前呼叫它。 | 合約測試 `test_delivery_quality_gate.py` 與 `validate_integration.py` | pending |
| AC-002 | REQ-002, REQ-010 | 技能文字要求先沿用專案既有檢查，沒有時把指令加進專案建置系統或 `scripts/check`，並寫進 README。 | 合約測試讀取 SKILL.md 確認規則 | pending |
| AC-003 | REQ-003, REQ-005 | 技能文字要求有既有警告時每次詢問「全部修完」或「只修改到的檔案」，不使用基準線；沒有既有警告時不問。 | 合約測試 | pending |
| AC-004 | REQ-004, REQ-005, REQ-011 | 技能文字要求每個改動至少一個自動化測試且整套通過；修 bug 要有重現測試；專案涉及硬體時每次詢問是否有硬體，有則以 validate-on-device 實機驗證，不涉及硬體時不問。 | 合約測試 | pending |
| AC-005 | REQ-006, REQ-012 | 報告格式參考檔列出功能測試、Lint、Typecheck、格式四項的指令與結果，技能文字規定缺一項不得宣告完成。 | 合約測試 | pending |
| AC-006 | REQ-008, REQ-009 | 預設工具表涵蓋 Python、C#、C/C++ 韌體、TypeScript/JavaScript；技能文字規定專案設定優先、表外語言先找後問，工具未安裝時徵得同意後代裝並明確回報失敗。 | 合約測試 | pending |
| AC-007 | REQ-006, REQ-013 | 組裝、發佈驗證、外掛合約測試、monorepo 測試、發佈前架構檢查全部通過；PR 含 minor changeset，合併後發佈新版。 | `assemble_plugin.py rehearse`、`validate_distribution.py`、unittest、`architecture_cli.py gate --phase release`、CI | pending |
| AC-008 | REQ-001 | 新版安裝後，在一個實際專案交付一個改動，報告列出四項實際結果。 | 人工檢查實際專案的交付報告（另案授權） | pending |

## Acceptance Mapping

```json
{
  "AC-001": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試與 validate_integration.py，確認技能存在、登記完整，implement 與 implement-spec 含呼叫敘述。"},
  "AC-002": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試，逐條比對 SKILL.md 中加入並記錄檢查指令的規則文字。"},
  "AC-003": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試，確認既有警告的詢問規則與不使用基準線的文字存在。"},
  "AC-004": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試，確認自動化測試、重現測試與硬體詢問規則文字存在。"},
  "AC-005": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試，確認報告格式參考檔列出四項且規定缺一不得完成。"},
  "AC-006": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行合約測試，確認預設工具表四種語言與安裝同意、失敗回報規則存在。"},
  "AC-007": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行組裝、發佈驗證、unittest 與發佈前架構檢查，CI 在 Linux 與 Windows 再跑一次；合併後確認版本 tag。"},
  "AC-008": {"evidence_claims": ["host-semantics"], "rationale": "新版安裝後在實際專案交付一個改動，人工檢查交付報告列出四項實際結果；需該專案另行授權。"}
}
```

## Relationships

| Source | Relation | Target |
|---|---|---|
| REQ-001 | depends_on | DEC-002 |
| DEC-002 | supersedes | DEC-001 |
| REQ-002 | depends_on | DEC-003 |
| REQ-003 | depends_on | DEC-004 |
| REQ-004 | depends_on | DEC-005 |
| REQ-005 | depends_on | DEC-006 |
| REQ-006 | depends_on | DEC-007 |
| REQ-007 | depends_on | DEC-008 |
| REQ-008 | depends_on | DEC-009 |
| REQ-009 | depends_on | DEC-010 |
| REQ-010 | depends_on | DEC-011 |
| REQ-011 | depends_on | DEC-012 |
| REQ-012 | depends_on | DEC-013 |
| REQ-013 | depends_on | DEC-014 |

## Out of Scope

- 本 skills repo 自己的 CI（另案）。
- 在 e84 等實際專案加入檢查指令（各專案另行 SPEC 與授權；AC-008 的實際驗證也屬之）。
- 修改 formatter-governance 的行為。

## Open Decisions

- None.

## Routing/Gates

- grilling
- spec-governance
- formatter-governance
- TDD
- Code review

## Revision History

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-12-20 | 草稿：記錄需求、已查證事實；改用 working-backwards 討論。 |
| 3 | 2026-12-20 | Q-001：客戶為開發者本人與接手的工程師。 |
| 5 | 2026-12-20 | Q-002：開發者為主角，適用任何專案；寫入標題與成功標準。 |
| 7 | 2026-12-21 | Q-003：痛點為常遇到、很痛。 |
| 9 | 2026-12-21 | Q-004：缺少檢查時把指令加進專案並記錄（DEC-003、REQ-002）。 |
| 11 | 2026-12-21 | Q-005：有既有警告時詢問使用者要全部修完或只修改到的檔案，不用基準線（DEC-004、REQ-003）。 |
| 13 | 2026-12-21 | Q-006：功能測試至少一個自動化測試且整套通過；有硬體時加做實機驗證（DEC-005、REQ-004）。 |
| 15 | 2026-12-21 | Q-007：每個新功能都重新詢問；專案不涉及硬體時不問硬體題（DEC-006、REQ-005）。 |
| 17 | 2026-12-21 | Q-008：交付報告列出三項結果，並以技能合約測試守住關卡（DEC-007、REQ-006）；寫入往回推的計畫。 |
| 19 | 2026-12-21 | Q-009：交給 ask-matt 討論工程細節。 |
| 21 | 2026-12-21 | Q-010：新增獨立技能 feature-quality-gate，由 implement 與 implement-spec 在交付前呼叫（DEC-008、REQ-007）。 |
| 23 | 2026-12-21 | Q-011：預設工具表涵蓋 Python、C#、C/C++ 韌體、TypeScript/JavaScript（DEC-009、REQ-008）。 |
| 25 | 2026-12-21 | Q-012：工具未安裝時徵得同意後代為安裝，失敗明確回報（DEC-010、REQ-009）。 |
| 27 | 2026-12-21 | Q-013：檢查指令寫進專案現有建置系統，沒有時建 scripts/check，並在 README 說明（DEC-011、REQ-010）。 |
| 29 | 2026-12-21 | Q-014：所有改到程式的交付都跑這道關卡（DEC-012、REQ-011）。 |
| 31 | 2026-12-21 | Q-015：格式由 formatter-governance 負責，交付報告列為第四項（DEC-013、REQ-012）。 |
| 33 | 2026-12-21 | Q-016：技能命名為 delivery-quality-gate（DEC-014、REQ-013）；寫入工程計畫、驗收條件與驗收對應，提交定稿確認。 |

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
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"fa3292b1d0dba203485952baa02ce6a4339d72399b157f639d4fc9a9ee014ada","event_type":"start","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":null,"previous_snapshot_hash":null,"recorded_at":"2026-12-20T15:55:45.463048+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":1,"snapshot_hash":"5da579147bb81fab3764fc356c69d25fc0bfd83157926156c158481c93347d42","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"b87c5c654881f105e3671f029150ae45b248e71a7440171a9e0be715494624b0","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-001@2"],"previous_event_hash":"fa3292b1d0dba203485952baa02ce6a4339d72399b157f639d4fc9a9ee014ada","previous_snapshot_hash":"5da579147bb81fab3764fc356c69d25fc0bfd83157926156c158481c93347d42","recorded_at":"2026-12-20T15:55:54.744797+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":2,"snapshot_hash":"0713ac8b33f4d64c6a1b7609ff89812088dac98b9e5ebf2f4e6300b92e469852","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DISC-002"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DISC-002"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"5e62bf34e4e234fd68080108984bc9ee2d9976b4c799e9e512ad942eef463496","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"b87c5c654881f105e3671f029150ae45b248e71a7440171a9e0be715494624b0","previous_snapshot_hash":"0713ac8b33f4d64c6a1b7609ff89812088dac98b9e5ebf2f4e6300b92e469852","recorded_at":"2026-12-20T15:57:31.325701+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":3,"snapshot_hash":"ab9068770c411ee9b6292752697a7f2a538191dd88125dbc2497e118bb6e1f52","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"97c69969545f43665b543c6b6c4e801419e16e71a129181eb0d9073af7cd6a02","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-002@4"],"previous_event_hash":"5e62bf34e4e234fd68080108984bc9ee2d9976b4c799e9e512ad942eef463496","previous_snapshot_hash":"ab9068770c411ee9b6292752697a7f2a538191dd88125dbc2497e118bb6e1f52","recorded_at":"2026-12-20T15:57:52.747604+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"}],"revision":4,"snapshot_hash":"cb31776a2b175213074a63b2837ac19a576065a2cf146a62b271423621338c36","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-002","DISC-003","REQ-001"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-002","DISC-003"],"changed_ids":["REQ-001"],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"9bb7e76fa0686a5b24ffa537a660c2c6029bf8e1dc4d85c74c2d5f1e522b4a9b","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"97c69969545f43665b543c6b6c4e801419e16e71a129181eb0d9073af7cd6a02","previous_snapshot_hash":"cb31776a2b175213074a63b2837ac19a576065a2cf146a62b271423621338c36","recorded_at":"2026-12-20T15:59:48.071155+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"}],"revision":5,"snapshot_hash":"f26bef293eb2f57101c634cc84b516b6984a48600c075861056a2543f1e301b2","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"1b615e546bf3145010039763eaa53138c0de35f757ac48ecdc4efa0bf609bf95","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-003@6"],"previous_event_hash":"9bb7e76fa0686a5b24ffa537a660c2c6029bf8e1dc4d85c74c2d5f1e522b4a9b","previous_snapshot_hash":"f26bef293eb2f57101c634cc84b516b6984a48600c075861056a2543f1e301b2","recorded_at":"2026-12-20T15:59:55.976108+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"}],"revision":6,"snapshot_hash":"c69a540f3f6c2afd8d84a7e4a7a55c3f877990f436478dc00b2b772ee7979a0c","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DISC-004"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DISC-004"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"bb3072538da54e220d9af209dcfc36adab51a9b63faead566ee36b9ad3ee43e7","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"1b615e546bf3145010039763eaa53138c0de35f757ac48ecdc4efa0bf609bf95","previous_snapshot_hash":"c69a540f3f6c2afd8d84a7e4a7a55c3f877990f436478dc00b2b772ee7979a0c","recorded_at":"2026-12-20T16:00:39.776931+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"}],"revision":7,"snapshot_hash":"95637f3d9c17f0da4c8c63f46d5c60f0ffc0ad7a8675a758f3fb196eb209f6af","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"24d939d3f5e248f24b4e131034bcdaf5c5a3ec569818e26997c42dcd7dcc8cc5","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-004@8"],"previous_event_hash":"bb3072538da54e220d9af209dcfc36adab51a9b63faead566ee36b9ad3ee43e7","previous_snapshot_hash":"95637f3d9c17f0da4c8c63f46d5c60f0ffc0ad7a8675a758f3fb196eb209f6af","recorded_at":"2026-12-20T16:00:46.501765+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"}],"revision":8,"snapshot_hash":"edf1b1e90a5f748e23b3cda72b91bbe7127471ecca767e9863b6528338a877f2","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-003","DISC-005","REQ-002"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-003","DISC-005","REQ-002"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"e682cd0a3453ac15af9b86c62c59dc586714d3b76022d6acc42a95f782e24cb6","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"24d939d3f5e248f24b4e131034bcdaf5c5a3ec569818e26997c42dcd7dcc8cc5","previous_snapshot_hash":"edf1b1e90a5f748e23b3cda72b91bbe7127471ecca767e9863b6528338a877f2","recorded_at":"2026-12-20T16:01:51.029634+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"}],"revision":9,"snapshot_hash":"c9f354fcc2fe50f1603099be42bf18e351055d674929628a3452271d7a2595df","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"2793afec93ac221e200253c8ec80250aaf9a9df3673e4bcbff245e621a9ab11f","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-005@10"],"previous_event_hash":"e682cd0a3453ac15af9b86c62c59dc586714d3b76022d6acc42a95f782e24cb6","previous_snapshot_hash":"c9f354fcc2fe50f1603099be42bf18e351055d674929628a3452271d7a2595df","recorded_at":"2026-12-20T16:01:57.741540+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"}],"revision":10,"snapshot_hash":"efb737078259ea107a89132b73ec51b105fdd7f3339f569cbc481ae6a5072e67","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-004","DISC-006","REQ-003"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-004","DISC-006","REQ-003"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"14d8639735c93fb7a0ab4fe7c1857eef48fc64583d4849288fe0443eba61ea69","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"2793afec93ac221e200253c8ec80250aaf9a9df3673e4bcbff245e621a9ab11f","previous_snapshot_hash":"efb737078259ea107a89132b73ec51b105fdd7f3339f569cbc481ae6a5072e67","recorded_at":"2026-12-20T16:03:50.705798+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"}],"revision":11,"snapshot_hash":"09debfc9e3a78ecae02aa15286c63cba51bc931bd8f79ccf03d176fde0e431d7","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"0062c5e5970a4bae88e40b3bc14bc0b5e395b1a257e1508b6e45e3255802c97c","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-006@12"],"previous_event_hash":"14d8639735c93fb7a0ab4fe7c1857eef48fc64583d4849288fe0443eba61ea69","previous_snapshot_hash":"09debfc9e3a78ecae02aa15286c63cba51bc931bd8f79ccf03d176fde0e431d7","recorded_at":"2026-12-20T16:03:59.691380+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"}],"revision":12,"snapshot_hash":"1df5d3fb4929f9a45a9477abf07fb0b27242a5edab169c03b412dd67f6c2db52","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-005","DISC-007","REQ-004"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-005","DISC-007","REQ-004"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"5deb5bbb31e18ea9b2e951a55fa6ce7ff4b17c5a07ed3f030a26f24f2626a3f1","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"0062c5e5970a4bae88e40b3bc14bc0b5e395b1a257e1508b6e45e3255802c97c","previous_snapshot_hash":"1df5d3fb4929f9a45a9477abf07fb0b27242a5edab169c03b412dd67f6c2db52","recorded_at":"2026-12-20T16:05:56.537924+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"}],"revision":13,"snapshot_hash":"091f8fdaf68edbd8fd0f4a9505c5eaa623fb4bf77c79b7c372660828ae90bc99","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"c752e86f03738775f8f2b36b7bd763e716928f62750178a5c3b4b49857ba6a03","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-007@14"],"previous_event_hash":"5deb5bbb31e18ea9b2e951a55fa6ce7ff4b17c5a07ed3f030a26f24f2626a3f1","previous_snapshot_hash":"091f8fdaf68edbd8fd0f4a9505c5eaa623fb4bf77c79b7c372660828ae90bc99","recorded_at":"2026-12-20T16:05:58.048308+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"}],"revision":14,"snapshot_hash":"862884d4accd000cb3ce60bb7d60e6c1341ff26282420a34cfec68d8701c067e","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-006","DISC-008","REQ-005"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-006","DISC-008","REQ-005"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"48a8ae943ff342e78014a7a3e4d927ff3e563b7b50be508b93272cc401ff82de","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"c752e86f03738775f8f2b36b7bd763e716928f62750178a5c3b4b49857ba6a03","previous_snapshot_hash":"862884d4accd000cb3ce60bb7d60e6c1341ff26282420a34cfec68d8701c067e","recorded_at":"2026-12-20T16:19:51.292977+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"}],"revision":15,"snapshot_hash":"adafe24508fd7dc0c05f47e4fdcbce0d807d97a1f8d55780147d9ed98c62a87c","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"3c07eba964e079e0972f305f3e183ccdb80f99938934265812caea9f8dd2bd87","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-008@16"],"previous_event_hash":"48a8ae943ff342e78014a7a3e4d927ff3e563b7b50be508b93272cc401ff82de","previous_snapshot_hash":"adafe24508fd7dc0c05f47e4fdcbce0d807d97a1f8d55780147d9ed98c62a87c","recorded_at":"2026-12-20T16:19:53.332469+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"}],"revision":16,"snapshot_hash":"7d433c63f5b37fce408126fb6b6f68d484216c8a3adfa43bf03a3ec4c55d8322","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-007","DISC-009","REQ-006"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-007","DISC-009","REQ-006"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"f96f95c3bb978561e80d6a8f0c0405d46a1db57d048b4d35d7d6f31552604667","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"3c07eba964e079e0972f305f3e183ccdb80f99938934265812caea9f8dd2bd87","previous_snapshot_hash":"7d433c63f5b37fce408126fb6b6f68d484216c8a3adfa43bf03a3ec4c55d8322","recorded_at":"2026-12-20T16:22:04.980919+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"}],"revision":17,"snapshot_hash":"1dfa70c820a395c72d9aee74ec5626941ac3cfcce8493b8cef1941c4d8774bb3","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"6890b99074a147c8ad91c6369adaf526133091dc52c5d3f8a38661a25bbc3736","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-009@18"],"previous_event_hash":"f96f95c3bb978561e80d6a8f0c0405d46a1db57d048b4d35d7d6f31552604667","previous_snapshot_hash":"1dfa70c820a395c72d9aee74ec5626941ac3cfcce8493b8cef1941c4d8774bb3","recorded_at":"2026-12-20T16:22:11.166350+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"}],"revision":18,"snapshot_hash":"4a7f5b38ff5d177c2c52f601aeeaf68f78e0f205e8f9a69053e23a6edce0f581","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DISC-010"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DISC-010"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"88729110d298b2982d36cd3b38bf0c3a5c71fc4a1fbe6b1d69622d2bcb9dd439","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"6890b99074a147c8ad91c6369adaf526133091dc52c5d3f8a38661a25bbc3736","previous_snapshot_hash":"4a7f5b38ff5d177c2c52f601aeeaf68f78e0f205e8f9a69053e23a6edce0f581","recorded_at":"2026-12-20T16:22:57.354385+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"}],"revision":19,"snapshot_hash":"0173b263a06ef8564886c972465be4ddc2c9427cf94f95eac5c038c357f34d5b","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"a37607a6e38d0ef2d81b4552c8f3a25e69a0fe57345d4b0f9996abc4fb6b502f","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-010@20"],"previous_event_hash":"88729110d298b2982d36cd3b38bf0c3a5c71fc4a1fbe6b1d69622d2bcb9dd439","previous_snapshot_hash":"0173b263a06ef8564886c972465be4ddc2c9427cf94f95eac5c038c357f34d5b","recorded_at":"2026-12-20T16:23:23.080864+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"}],"revision":20,"snapshot_hash":"bcceb69f7212a10081d4c73e04d5246981acac8cc8c8204216b74de73e64e47f","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-008","DISC-011","REQ-007"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-008","DISC-011","REQ-007"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"d8a0c44f2c1a5ca968ffb8a9fe1f6efc839833c173f8505cc0522c5be934148b","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"a37607a6e38d0ef2d81b4552c8f3a25e69a0fe57345d4b0f9996abc4fb6b502f","previous_snapshot_hash":"bcceb69f7212a10081d4c73e04d5246981acac8cc8c8204216b74de73e64e47f","recorded_at":"2026-12-20T16:25:47.428209+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"}],"revision":21,"snapshot_hash":"24e330ab9df13cd65b6d4c9f199c84a6540f49d205d35690fdc1327b49e8712d","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"317d723cdbd33e8cb7aad7b02e27daf4517df8937a3ab9d2c8139d7cd383b26a","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-011@22"],"previous_event_hash":"d8a0c44f2c1a5ca968ffb8a9fe1f6efc839833c173f8505cc0522c5be934148b","previous_snapshot_hash":"24e330ab9df13cd65b6d4c9f199c84a6540f49d205d35690fdc1327b49e8712d","recorded_at":"2026-12-20T16:25:49.250276+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"}],"revision":22,"snapshot_hash":"937b145efcc21a702b91cf37d915bba3dd93cfe8d5029b88a055187c6bfaea42","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-009","DISC-012","REQ-008"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-009","DISC-012","REQ-008"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"e68fdae6a31f35235dff36ced93d66ddccf1019c5ffaf78f7c70e42985480229","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"317d723cdbd33e8cb7aad7b02e27daf4517df8937a3ab9d2c8139d7cd383b26a","previous_snapshot_hash":"937b145efcc21a702b91cf37d915bba3dd93cfe8d5029b88a055187c6bfaea42","recorded_at":"2026-12-20T16:26:41.555103+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"}],"revision":23,"snapshot_hash":"14f24c008a1ddeaf8ef3accf6a4831b022f0e27d870d8a62b44f98c7049bcea8","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"4198a35dd0e80c64e1d4b106384c82bd2f48e42a18dd33040c1c792bcbea8d82","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-012@24"],"previous_event_hash":"e68fdae6a31f35235dff36ced93d66ddccf1019c5ffaf78f7c70e42985480229","previous_snapshot_hash":"14f24c008a1ddeaf8ef3accf6a4831b022f0e27d870d8a62b44f98c7049bcea8","recorded_at":"2026-12-20T16:26:43.207963+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"}],"revision":24,"snapshot_hash":"0d0d07d3149c0431f6170e3e191a90fa70feee31bb042b61f440c5f9fd9610a5","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-010","DISC-013","REQ-009"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-010","DISC-013","REQ-009"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"869008534e38d98dc2ec3fac32c9d96ac03efec3ed7bce2f1f741f3f86dbd853","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"4198a35dd0e80c64e1d4b106384c82bd2f48e42a18dd33040c1c792bcbea8d82","previous_snapshot_hash":"0d0d07d3149c0431f6170e3e191a90fa70feee31bb042b61f440c5f9fd9610a5","recorded_at":"2026-12-20T16:28:07.625913+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"}],"revision":25,"snapshot_hash":"2df150ae802dd014b507c51a2b55b567b7ec218a324d063a9b672ef4867a85e6","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"027d833d37464f73cf8e48220e50c705ee4c59c5c811ea874245b7d1c846e1ca","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-013@26"],"previous_event_hash":"869008534e38d98dc2ec3fac32c9d96ac03efec3ed7bce2f1f741f3f86dbd853","previous_snapshot_hash":"2df150ae802dd014b507c51a2b55b567b7ec218a324d063a9b672ef4867a85e6","recorded_at":"2026-12-20T16:28:09.477275+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"}],"revision":26,"snapshot_hash":"0611e236ac94962846ad98f909e6d9e7aca04e8c284ff338969141cb5c6ae942","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-011","DISC-014","REQ-010"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-011","DISC-014","REQ-010"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"26cd7e8759b8cd1f176ef64bc2e63516b13785b626aa509b43cead214589a6e0","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"027d833d37464f73cf8e48220e50c705ee4c59c5c811ea874245b7d1c846e1ca","previous_snapshot_hash":"0611e236ac94962846ad98f909e6d9e7aca04e8c284ff338969141cb5c6ae942","recorded_at":"2026-12-20T16:29:08.382785+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"}],"revision":27,"snapshot_hash":"9353d52c2e7153e79b40a49cefc0187134cbc6b18fac75ae2430d0bda04f5cb1","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"cf5213c195c0c5385b6d2092932fbd4b876cf5eed3d17cc7f057c28e03f15ba1","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-014@28"],"previous_event_hash":"26cd7e8759b8cd1f176ef64bc2e63516b13785b626aa509b43cead214589a6e0","previous_snapshot_hash":"9353d52c2e7153e79b40a49cefc0187134cbc6b18fac75ae2430d0bda04f5cb1","recorded_at":"2026-12-20T16:29:13.722016+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"}],"revision":28,"snapshot_hash":"6e148df72d0f15ca41a9cf31b69e55041bad26149de500311f8968c0f743ba0b","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-012","DISC-015","REQ-011"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-012","DISC-015","REQ-011"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"2c2e21d58b0f567600fc881c1444877ca316e3182928f3720f2b5f480db6e997","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"cf5213c195c0c5385b6d2092932fbd4b876cf5eed3d17cc7f057c28e03f15ba1","previous_snapshot_hash":"6e148df72d0f15ca41a9cf31b69e55041bad26149de500311f8968c0f743ba0b","recorded_at":"2026-12-20T16:30:08.937957+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"},{"relation":"depends_on","source":"REQ-011","target":"DEC-012"}],"revision":29,"snapshot_hash":"f0712bcbed229d4b15feb3699b8c5f0c99d9689e0c652e8d04073670c91a147f","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"2ca8a5cbfa31a95f7aa5e7fc0508749b1ec4ff10bca3233278ff43b312244c0f","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-015@30"],"previous_event_hash":"2c2e21d58b0f567600fc881c1444877ca316e3182928f3720f2b5f480db6e997","previous_snapshot_hash":"f0712bcbed229d4b15feb3699b8c5f0c99d9689e0c652e8d04073670c91a147f","recorded_at":"2026-12-20T16:30:10.626080+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"},{"relation":"depends_on","source":"REQ-011","target":"DEC-012"}],"revision":30,"snapshot_hash":"6c42af5128b41e4f2ab06b41d8571d035148b1e3ccbc08594d3cf1a6ae358396","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["DEC-013","DISC-016","REQ-012"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["DEC-013","DISC-016","REQ-012"],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"511923b64ccc001d330327207eac9293643346e577a750880f65157a2a8ed511","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。"],"previous_event_hash":"2ca8a5cbfa31a95f7aa5e7fc0508749b1ec4ff10bca3233278ff43b312244c0f","previous_snapshot_hash":"6c42af5128b41e4f2ab06b41d8571d035148b1e3ccbc08594d3cf1a6ae358396","recorded_at":"2026-12-20T16:32:00.690035+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"},{"relation":"depends_on","source":"REQ-011","target":"DEC-012"},{"relation":"depends_on","source":"REQ-012","target":"DEC-013"}],"revision":31,"snapshot_hash":"3e9c98fa15e19f4edb4617b9aadf11820898527291cfdf20f832ed98f6c8e560","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"242a5500e14ac99f390bcf28de124b9604caa1e90ab812e93f92790d7d8d6425","event_type":"reconcile","event_version":1,"open_decisions":["主要客戶、成功樣貌、痛點與範圍（working-backwards 進行中）。","Q-016@32"],"previous_event_hash":"511923b64ccc001d330327207eac9293643346e577a750880f65157a2a8ed511","previous_snapshot_hash":"3e9c98fa15e19f4edb4617b9aadf11820898527291cfdf20f832ed98f6c8e560","recorded_at":"2026-12-20T16:32:02.415769+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"},{"relation":"depends_on","source":"REQ-011","target":"DEC-012"},{"relation":"depends_on","source":"REQ-012","target":"DEC-013"}],"revision":32,"snapshot_hash":"b26703435e9b5a6110b641d84f8dd2a34a47cf4d9429d8b896c5ac38759f4fe9","verdict":"BLOCKED","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":["AC-001","AC-002","AC-003","AC-004","AC-005","AC-006","AC-007","AC-008","DEC-014","DISC-017","REQ-013"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":["AC-001"],"added_ids":["AC-002","AC-003","AC-004","AC-005","AC-006","AC-007","AC-008","DEC-014","DISC-017","REQ-013"],"changed_ids":["AC-001"],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"4025c5104830117bf76a7afcd7284a687962f9346d31285d48d1b460c7caa2eb","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"242a5500e14ac99f390bcf28de124b9604caa1e90ab812e93f92790d7d8d6425","previous_snapshot_hash":"b26703435e9b5a6110b641d84f8dd2a34a47cf4d9429d8b896c5ac38759f4fe9","recorded_at":"2026-12-20T16:33:24.545712+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-002"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-003"},{"relation":"depends_on","source":"REQ-003","target":"DEC-004"},{"relation":"depends_on","source":"REQ-004","target":"DEC-005"},{"relation":"depends_on","source":"REQ-005","target":"DEC-006"},{"relation":"depends_on","source":"REQ-006","target":"DEC-007"},{"relation":"depends_on","source":"REQ-007","target":"DEC-008"},{"relation":"depends_on","source":"REQ-008","target":"DEC-009"},{"relation":"depends_on","source":"REQ-009","target":"DEC-010"},{"relation":"depends_on","source":"REQ-010","target":"DEC-011"},{"relation":"depends_on","source":"REQ-011","target":"DEC-012"},{"relation":"depends_on","source":"REQ-012","target":"DEC-013"},{"relation":"depends_on","source":"REQ-013","target":"DEC-014"}],"revision":33,"snapshot_hash":"c144ceabd294cc440376e8177885159b55561929b58c36c512b69da5ecc66755","verdict":"PASS","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"ddfbaba871bf48b195a6a5dd18e18181","event_hash":"cd8419a96808f1ab4a0a91a81c02fa94181aa2f9f26904a195a14dfdb9606a65","event_type":"materialize","event_version":1,"open_decisions":[],"previous_event_hash":"4025c5104830117bf76a7afcd7284a687962f9346d31285d48d1b460c7caa2eb","previous_snapshot_hash":"c144ceabd294cc440376e8177885159b55561929b58c36c512b69da5ecc66755","recorded_at":"2026-12-20T16:34:12.664205+00:00","relationships":[],"revision":33,"snapshot_hash":"8156045b7d18ce02548f583695212f9d12e8094bc5229ff5f7a3e2c3ae5253f8","verdict":"PASS","working_id":"WORKING-SPEC-7856afbce97b-feature-quality-checks"}
```
<!-- spec-audit:end -->
