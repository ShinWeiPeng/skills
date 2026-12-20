---
spec_version: 1
spec_id: SPEC-0068
revision: 8
status: confirmed
change_set: governed-engineering-claude-code-support
branch_ref: fix/linux-launcher-executable
---
# Governed Engineering Skills 支援 Claude Code

## Problem
governed-engineering-skills 的技能內容、安裝程式與問答契約以 Codex 為前提：

- 安裝程式（Windows `.cmd`/`install-marketplace.ps1`、Linux `.sh`/`.desktop`/`install-marketplace.sh`）只安裝 Codex CLI 與 `governed-engineering` Codex Marketplace，結束訊息也只提 Codex。
- `.claude-plugin/plugin.json` 的 `repository` 指向上游 `https://github.com/mattpocock/skills`，而實際來源是 `ShinWeiPeng/skills`。
- 技能 Markdown 以 Codex 的 `$skill-name` 語法呼叫其他技能（`skills/` 內 23 個檔案共約 51 處，另有 `docs/engineering/*.md` 頁面與 4 個測試檔斷言這些字串）。Claude Code 不認得 `$name`，`$` 前綴會被當成一般文字或變數。
- ask-matt `decision-question-contract.md`、spec-governance `SKILL.md` 與 `scripts/spec_contract.py` 的問答介面只列出 Codex 的 `request_user_input` / `request_user_input_async`，沒有 Claude Code 的 `AskUserQuestion`，所以 Claude Code 回報這個介面時，`question-policy` 會因介面不明而拒絕。
- 技能說明文字把執行者寫成「Codex」，例如「Codex 執行／Codex 無法操作」（clarify-improvement-proposals、validate-on-device、engineering-risk-routing、govern-modular-event-architecture 等）。
- README 的安裝與使用說明只寫 Codex。
- 另外，doc-coauthoring 的 `SKILL.md` 有兩句不通順的文字：「the platform web app web interface」與「What would they type into the platform web app?」。
- （第 4 版）Claude Code 路徑要求 PATH 上已有 `claude`。只透過 VS Code 擴充套件使用 Claude Code 的機器，PATH 上沒有 `claude`，雙擊安裝後只看到錯誤，必須另外手動執行官方安裝指令，無法一鍵完成。
- （第 6 版）目標選單「2) Claude Code」看不出會一併安裝 Claude Code CLI。discussion-picker-hook 已安裝時，`offer` 不輸出任何文字，使用者無法得知是否做過檢查及檢查結果。

## Solution
在不改變 Codex 行為與既有治理語意的前提下，加入 Claude Code 這個平行平台：

1. **安裝程式**：新增目標選擇 `codex`、`claude`、`both`。PowerShell 用 `-Target`，sh 用 `--target=`。雙擊互動時以編號詢問，非互動且未指定時預設 `codex`，維持現有行為。Claude 路徑：確認 `claude` CLI 存在，缺少時依第 9 點自動安裝，然後新增或更新 repository-root 的 Claude Marketplace（`ShinWeiPeng/skills`，marketplace 名稱 `mattpocock`），再安裝 `mattpocock-skills@mattpocock` 並確認已安裝。實作前以 `claude plugin --help` 等實際輸出核對子命令與參數，不憑記憶。啟動器結束訊息依目標顯示。
2. **Claude manifest**：`repository` 改為 `https://github.com/ShinWeiPeng/skills`。
3. **中性技能呼叫**：技能與 docs 頁面中的 `` `$skill-name` `` 一律改為 `` the `skill-name` skill ``（例如「invoke the `engineering-risk-routing` skill」）；ask-matt 的 `` `/formatter-governance` `` 也一併改寫。frontmatter `description` 內的引用同樣改寫。Codex 專用的 `plugins/governed-engineering-skills/.codex-plugin/plugin.json` `defaultPrompt` 保留 `$` 語法，因為那是 Codex 原生介面。斷言舊字串的測試同步更新。
4. **AskUserQuestion 對應**：`AskUserQuestion` 加為合法問答介面，並與 `request_user_input*` 一樣正規化為 `structured-menu`。**政策不變**：Default／未知模式一律不得使用選單，只有已啟用的 Plan 模式且主機允許時才可使用；失敗、重試紀錄也以 `structured-menu` 共用。文件改為列出兩個平台的工具名稱，並新增 Claude 介面在允許與拒絕兩種情況的測試。
5. **執行者中性化**：技能內容中把「Codex」當執行者的句子改為「the agent」。下列內容不改：功能性路徑（`.codex/on-device.local.yaml`、managed-delivery 的 `.codex` 排除規則）、`architecture/` 下的歷史 ADR／ALG 紀錄、ask-matt `PHASE-BOUNDARIES.md` 中已中性的「Claude → Codex」範例，以及 Codex manifest。
6. **文件與路由**：README 新增 Claude Code 安裝段落（啟動器的目標選擇、手動 `claude plugin` 指令），`/setup-matt-pocock-skills` 說明改為適用兩個平台。依 CLAUDE.md 的規定重新檢查 ask-matt 路由，確認沒有殘留平台專屬的呼叫寫法。
7. **Changeset**：engineering 套件新增 `plugins/governed-engineering-skills/.changeset/claude-code-support.md`（minor）。doc-coauthoring 修正兩句文字，另附 `doc-coauthoring/.changeset/*.md`（patch）。CHANGELOG 由 Version PR 依 changeset 產生，本 PR 不直接修改。
8. **登記**：在 `.github/validation/layout.yaml` 把本 SPEC 登記為 specification。只以部分暫存（`git add -p`）加入這一行，使用者在工作區尚未提交的其他修改不暫存、不改動。
9. **（第 4 版）自動安裝 Claude Code CLI**：Claude 路徑找不到 `claude` 時，以目前使用者身分（不經 sudo／系統管理員權限）執行 Anthropic 官方原生安裝程式：Linux 為 `https://claude.ai/install.sh`（以 bash 執行），Windows 為 `https://claude.ai/install.ps1`。官方腳本自行比對下載檔的 SHA-256。互動與 `--non-interactive`／`-NonInteractive` 模式行為相同。Linux 下載腳本時優先用 `curl`，沒有時用 `wget`；兩者都沒有且選了 Claude 目標，就把 `curl` 加入 `apt`／`dnf` 前置套件。安裝後先找 PATH，再找官方安裝位置（Linux `$HOME/.local/bin/claude`，Windows `%USERPROFILE%\.local\bin\claude.exe`），以找到的絕對路徑繼續新增 marketplace 與安裝 plugin。若 `claude` 不在目前 PATH，結束訊息提醒開新終端機才能直接輸入 `claude`。下載或安裝失敗時，顯示官方安裝說明網址並以非零退出碼結束；`both` 中 Codex 結果不受影響。`distribution/installer-providers.json` 的 `automatic_cli_install` 改為 `true`，並記錄兩個官方安裝腳本網址；`validate_distribution.py` 與測試同步更新。README 的 Claude Code 安裝段落改寫為自動安裝。engineering 套件另附 changeset（minor）。
10. **（第 6 版）選單文字**：Linux 與 Windows 的 engineering 目標選單第 2 項由「Claude Code」改為「Claude Code + CLI」。第 1、3 項與 `--target`／`-Target` 參數不變。
11. **（第 6 版）hook 檢查結果**：`discussion-picker-hook/scripts/install.py offer` 偵測到 hook 已安裝時，印出 `discussion-picker-hook is already installed: <settings.json 路徑>`（沿用 `install` 已有的訊息），仍不詢問也不寫入。此程式由三個安裝程式共用，所以 engineering、doc-coauthoring、working-backwards 選了 Claude Code 目標時都會顯示；只選 Codex 時仍不檢查。未安裝時的詢問與提示行為不變。hook 套件不在 `release-packages.json`，不另加 changeset，改由 engineering changeset 記錄。

## User Stories
- Claude Code 使用者雙擊啟動器、選擇 Claude Code 或兩者，就能安裝並使用同一套治理技能。
- 在 Claude Code 中，技能之間的交接文字可以直接讀懂，也能用 Skill 工具呼叫，不會出現 Codex 專用的 `$` 語法。
- 在 Claude Code 的 Plan 模式中，`AskUserQuestion` 依相同政策被允許；在 Default 模式中被拒絕。
- 既有 Codex 使用者的安裝、呼叫與問答行為不變。

## Requirements
| ID | Requirement |
| --- | --- |
| REQ-001 | Windows 與 Linux 安裝程式支援 `codex`／`claude`／`both`，提供互動選擇與 CLI 參數。非互動未指定時為 `codex`。Claude 路徑缺少 CLI 時依 REQ-008 自動安裝（DEC-006 取代 DEC-002）。`both` 中任一目標失敗時，回報並保留原始退出碼。 |
| REQ-002 | `.claude-plugin/plugin.json` 的 `repository` 為 `https://github.com/ShinWeiPeng/skills`，並通過 `claude plugin validate . --strict`。 |
| REQ-003 | 已推廣的 `skills/engineering`、`skills/productivity` 與 `docs/` 中，不再以 `$skill-name` 呼叫技能，改用中性寫法。Codex manifest 保持原樣。 |
| REQ-004 | spec-governance 的 `question-policy` 及問答紀錄接受 `AskUserQuestion`，並視為 `structured-menu`。模式政策、失敗介面封鎖與重試語意都不變。 |
| REQ-005 | 技能說明不再把 Codex 當成唯一執行者；功能性路徑、歷史架構紀錄與 Codex manifest 不變。 |
| REQ-006 | README、ask-matt 路由與 changeset（engineering minor、doc-coauthoring patch）同步更新；doc-coauthoring 的兩句文字修正為通順的英文。 |
| REQ-007 | 只暫存本次明確檢視過的路徑；不使用 `git add -A`、不修改 consumer 分支、不改動使用者在工作區尚未提交的修改。 |
| REQ-008 | Windows 與 Linux 安裝程式在 Claude 路徑缺少 `claude` 時，於所有執行模式以目前使用者身分執行官方原生安裝程式，再以 PATH 或官方安裝位置的絕對路徑完成 marketplace 與 plugin 安裝；Linux 缺少 `curl` 與 `wget` 時補裝 `curl`；安裝失敗時顯示官方說明並回傳非零退出碼；provider manifest 的 `automatic_cli_install` 為 `true` 並由驗證強制。 |
| REQ-009 | Linux 與 Windows engineering 安裝程式的目標選單第 2 項顯示為「Claude Code + CLI」；其他選項與參數不變（DEC-008）。 |
| REQ-010 | `discussion-picker-hook` 的 `offer` 在 hook 已安裝時，輸出 `discussion-picker-hook is already installed: <settings.json 路徑>`，不詢問、不寫入；未安裝時的行為不變（DEC-008）。 |

## Acceptance Criteria
| ID | Criterion | Requirements | Validation Method | Expected Output / Pass condition | Evidence |
| --- | --- | --- | --- | --- | --- |
| AC-001 | 安裝程式的目標選擇、預設值與失敗處理正確。 | REQ-001 | 以假的 `codex`／`claude` 命令（mock）執行 ps1 與 sh 的每個目標、缺 CLI、無效參數、`both` 部分失敗等情況；在現有安裝程式測試中新增案例。 | 每個目標呼叫的命令序列正確，退出碼正確；真實 Claude Code 安裝標記為 NOT RUN（本機沒有 `claude` CLI）。 | PASS（mock）：Windows PowerShell 測試覆蓋 Claude 目標的 add、update、衝突與缺少 CLI；WSL Ubuntu 24.04 上的 POSIX 測試覆蓋 claude／both／無效目標（Codex 舊測試以 python3 代替 node）。真實 Claude Code 安裝：NOT RUN。 |
| AC-002 | Claude manifest 有效，且只列出已推廣的技能。 | REQ-002 | `claude plugin validate . --strict`；`python scripts/validate_distribution.py`。 | 兩者皆通過。若本機沒有 `claude` CLI，validate 結果標記為 NOT RUN，並請使用者執行。 | `validate_distribution.py` PASS；`claude plugin validate . --strict`：NOT RUN（本機沒有 `claude` CLI）。第 8 版補跑（Claude Code 2.1.347）：非 strict PASS；`--strict` FAIL，唯一警告為 plugin 根目錄 `CLAUDE.md` 不會被載入為專案 context，此檔早於本變更，未在本分支處理。 |
| AC-003 | 已推廣的技能與 docs 中沒有殘留的 `$skill-name`。 | REQ-003 | 以 grep 搜尋 `` `\$[a-z][a-z0-9-]+` `` 並比對技能名稱清單；執行更新後的技能契約測試。 | 除 Codex manifest 外沒有命中，測試通過。 | PASS：已推廣技能、docs 與 README 中 `$skill-name` 命中數為 0；相關技能契約測試通過。 |
| AC-004 | `AskUserQuestion` 的政策與既有介面一致。 | REQ-004 | 新增單元測試：Plan 模式且允許時通過；Default／未知模式拒絕；`presentation-failed` 之後封鎖 `structured-menu`；`retry-requested` 之後解除封鎖。 | 全部通過，既有 `request_user_input*` 測試不變。 | PASS：`QuestionPresentationTests` 16 項全過，含新增的 AskUserQuestion 允許、拒絕、失敗與重試案例。 |
| AC-005 | 執行者已中性化，且例外範圍正確。 | REQ-005 | 以 grep 搜尋 `Codex` 並逐一檢視剩餘命中。 | 剩餘命中只屬於 Solution 第 5 點列出的例外。 | PASS：剩餘 `Codex` 只出現在 PHASE-BOUNDARIES 範例、問答工具名稱說明、核准者禁止名單說明，以及 architecture 歷史紀錄。 |
| AC-006 | 套件整體驗證通過。 | REQ-006, REQ-007 | `python .github/scripts/prepare_validation.py`；跨套件 unittest；`python governed-engineering-skills/scripts/assemble_plugin.py rehearse`；engineering 套件測試；`git diff --cached --stat` 檢查暫存範圍。 | 全部通過；暫存內容只有本次變更，`layout.yaml` 只多一行 SPEC-0068。 | 跨套件 72 項 OK；`rehearse` PASS；兩個套件的版本檢查 PASS；distribution 42 項 OK。其他套件的失敗在乾淨 HEAD 上同樣出現（5 MB 邊界、ladder、architecture setUpClass），或屬於 Windows 上的偶發失敗（單獨重跑皆通過）。 |

| AC-007 | 缺少 `claude` 時自動安裝並完成 plugin 安裝。 | REQ-008 | 以假的 `curl`／`wget`／下載來源（mock，不連網）執行 sh 與 ps1：官方腳本建立 `~/.local/bin/claude` 後，後續命令改用該絕對路徑；下載失敗、安裝後仍找不到 `claude`、`--non-interactive`、`both` 部分失敗、缺少 curl 與 wget 時補裝 `curl`；`validate_distribution.py` 在 `automatic_cli_install` 不為 `true` 時報錯。真實安裝：在這台 Ubuntu 26.04 上雙擊 engineering 啟動器選 2。 | mock 測試全部通過；跨套件測試、distribution 測試與 `rehearse` 通過；真實雙擊安裝顯示 READY。 | PASS（mock）：Linux 新增 3 項測試（curl 與 wget 下載後完成 plugin 安裝；下載失敗、官方安裝程式失敗、安裝後找不到 `claude`；缺少 curl 與 wget 時補裝 `curl`），distribution 48 項 OK（2 項 Windows 略過）；Windows 測試案例已更新，但需 Windows 主機，NOT RUN；改以 pwsh 抽出安裝器函式，實際執行成功、失敗、找不到三種情況，結果符合預期。`validate_distribution.py` PASS；`version_governance.py check` PASS；跨套件 96 項 OK；`rehearse` PASS。真實雙擊安裝：PASS，使用者在本機 Ubuntu 26.04 雙擊選 2，官方安裝程式裝好 Claude Code 2.1.347（`~/.local/bin/claude`），接著加入 marketplace、安裝 `mattpocock-skills@mattpocock`，顯示 READY，結束碼 0。 |

| AC-008 | 選單第 2 項顯示「Claude Code + CLI」。 | REQ-009 | 安裝程式測試以 PTY（Linux）擷取互動選單輸出；檢查 ps1 原始碼的選單文字。 | 輸出包含 `2) Claude Code + CLI`，選 2 仍為 `claude` 目標。 | PASS：新增 PTY 測試以互動選 2，輸出含 `2) Claude Code + CLI` 並完成 READY；Windows 選單文字測試通過（原始碼檢查）。 |
| AC-009 | hook 已安裝時顯示檢查結果。 | REQ-010 | 暫存 HOME 先 `install` 再 `offer`（互動與 `--non-interactive` 兩種）；engineering 安裝器 Claude 目標在 hook 已安裝時的輸出。 | 輸出 `discussion-picker-hook is already installed:` 與 settings 路徑，settings.json 內容不變；未安裝時的既有測試仍通過。 | PASS：hook 單元測試涵蓋互動與 `--non-interactive` 兩種 `offer`，輸出訊息與路徑，settings.json 位元組不變；engineering PTY 測試在 hook 已安裝時輸出該訊息、未出現 `[y/N]`。跨套件 96 項 OK；distribution 50 項 OK（2 項 Windows 略過）；`validate_distribution.py`、`version_governance.py check`、`rehearse` PASS；ShellCheck（warning 以上）與 pwsh 語法解析無錯誤。 |

## Relationships
| Source | Relation | Target |
| --- | --- | --- |
| REQ-001 | refines | SPEC-0013 |
| REQ-006 | refines | SPEC-0064 |
| REQ-010 | refines | SPEC-0071 |

## Out of Scope
- 不改名 Claude plugin（`mattpocock-skills`），也不改 marketplace 名稱（`mattpocock`），依 DEC-001 維持原名。
- 不修改 Codex manifest、`marketplace-release`／`plugin-release/*` consumer 分支、已發布的 tag，也不發布 release。
- 不改寫 `architecture/` 下的歷史決策紀錄。
- 不調整 Default 模式的選單政策。
- 不在使用者的真實 profile 上做 Claude Code 安裝驗收。

## Decisions
| ID | Decision | Source |
| --- | --- | --- |
| DEC-001 | `.claude-plugin/plugin.json` 與根目錄 `marketplace.json` 只改 `repository` 與 `description` 措辭；`name`、`author`、`homepage` 維持原樣，保留 `mattpocock-skills@mattpocock` 安裝 ID。 | user:manifest-fields |
| DEC-002 | 缺少 `claude` CLI 時不自動安裝，顯示官方安裝說明並以非零退出碼結束。 | user:missing-claude-cli |
| DEC-003 | Claude plugin 版本由 `1.3.1` 升到 `1.4.0`（與 OpenAI Plugin SemVer 互相獨立）。 | user:claude-plugin-version |
| DEC-004 | 將 `claude` 加入 6 份 `BANNED_AI_APPROVERS`，並同步 manifest-schema 文件說明；新增對應測試。 | user:banned-approvers |
| DEC-005 | 使用者檢視第 2 版規格後明確指示「開始執行」。 | user:start-execution |
| DEC-006 | 取代 DEC-002：缺少 `claude` CLI 時自動安裝；採用官方原生安裝程式（Linux `install.sh`、Windows `install.ps1`），不用 npm；Linux 與 Windows 皆適用，含非互動模式。 | user:auto-install-claude-cli |
| DEC-007 | 使用者檢視第 4 版規格後明確指示「開始執行」。 | user:start-execution-rev4 |
| DEC-008 | 依真實安裝畫面回饋：選單第 2 項改為「Claude Code + CLI」；hook 已安裝時顯示檢查結果，訊息沿用 `is already installed: <路徑>`，三個安裝程式共用。 | user:installer-screenshot-feedback |
| DEC-009 | 使用者檢視第 6 版規格後明確指示「開始執行」。 | user:start-execution-rev6 |

## Open Decisions
None.

## Routing/Gates
第 1～3 版：使用者已指示「開始執行」（DEC-005），已在 feat/claude-code-support 分支實作並合併。
第 4 版：使用者已指示「開始執行」（DEC-007），已在 fix/linux-launcher-executable 分支實作 REQ-008，真實雙擊安裝驗收 PASS。
第 6 版：使用者已指示「開始執行」（DEC-009），已實作 REQ-009、REQ-010。


## Discussion Context
### DISC-001: 目標與範圍
- **Situation:** 套件偏向 Codex，使用者要在 Claude Code 中使用。
- **User answer:** 開新分支並開 PR；先寫 SPEC 等確認；修改範圍為安裝程式、manifest repository、`$` 語法、AskUserQuestion、Codex 字樣、README／路由／changeset；順帶修正 doc-coauthoring 的兩句文字；驗證方式為 plugin validate、unittest 與 rehearse。
- **Resulting impact:** REQ-001～REQ-007。

### DISC-002: main 上尚未提交的修改
- **Situation:** `layout.yaml`、SPEC-0064／0067 有修改，`specs/history` 有一個檔案被刪除，另有 18 份未追蹤的 SPEC。
- **User answer:** 帶著切分支，不暫存。
- **Resulting impact:** 已建立分支 `feat/claude-code-support`；REQ-007；`layout.yaml` 以部分暫存處理。

### DISC-003: 缺少 `claude` CLI 的一鍵安裝
- **Situation:** 在 Ubuntu 26.04（XFCE／XRDP）上，Claude Code 只存在於 VS Code 擴充套件內附的程式，PATH 上沒有 `claude`；雙擊 engineering 啟動器選 2 時顯示 DEC-002 的錯誤。使用者要求一鍵完成。
- **Options and tradeoffs:** 自動安裝或先詢問再安裝或維持 DEC-002；官方原生安裝程式（Anthropic 建議、免 root、腳本自行比對 SHA-256，但腳本本身沒有固定雜湊）或 npm（與 Codex 相同由 npm 驗證完整性，但 Claude 目標需要 node/npm，且已非建議途徑）；範圍為 Linux＋Windows 全模式、僅互動模式或僅 Linux。
- **User answer:** 自動安裝；官方原生安裝程式；Linux＋Windows，所有模式。
- **Resulting impact:** DEC-006；REQ-001 修訂；REQ-008；AC-007；Solution 第 9 點。

### DISC-004: 真實安裝畫面回饋
- **Situation:** 雙擊安裝成功，但選單第 2 項沒有說明會安裝 CLI；hook 先前已由 doc-coauthoring 安裝，`offer` 靜默結束，畫面沒有任何 hook 相關訊息。
- **User answer:** `claude code 改成claude code + CLI。訊息沒有顯示是否有安裝discussion-picker-hook或是檢查結果`
- **Resulting impact:** DEC-008；REQ-009、REQ-010；AC-008、AC-009；Solution 第 10、11 點。

## Revision History
| Revision | Date | Change |
| --- | --- | --- |
| 1 | 2026-11-27 | 草稿：盤點 Codex 專屬用法，提出 Claude Code 支援範圍、驗收方式與待決事項。 |
| 2 | 2026-11-27 | 使用者採納四項建議（DEC-001～DEC-004），無待決事項。 |
| 3 | 2026-11-27 | 開始執行；記錄實作驗證證據。Changeset 依規定附上 release-intent.json。 |
| 4 | 2026-12-15 | 重新開啟：使用者要求缺少 `claude` 時一鍵自動安裝（DISC-003）。DEC-006 取代 DEC-002，新增 REQ-008、AC-007，等待「開始執行」。 |
| 5 | 2026-12-15 | 開始執行（DEC-007）；實作 REQ-008，記錄 AC-007 的 mock 與本機驗證證據。 |
| 6 | 2026-12-15 | 記錄真實雙擊安裝 PASS；依使用者回饋（DISC-004）新增 DEC-008、REQ-009、REQ-010、AC-008、AC-009，等待「開始執行」。 |
| 7 | 2026-12-15 | 開始執行（DEC-009）；實作 REQ-009、REQ-010，記錄 AC-008、AC-009 證據；README 與 engineering changeset 同步。 |
| 8 | 2026-12-15 | 第 4～7 版的變更已實作並驗收；補跑 AC-002 的 `claude plugin validate`：非 strict PASS、`--strict` 因既有根目錄 `CLAUDE.md` 警告 FAIL，因此維持 confirmed，不標為 implemented。 |
