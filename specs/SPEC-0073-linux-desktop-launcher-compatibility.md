---
spec_version: 1
spec_id: SPEC-0073
revision: 4
status: implemented
change_set: linux-desktop-launcher-compatibility
branch_ref: fix/linux-launcher-executable
---
# Linux 桌面啟動器在 Thunar（XFCE）可執行

## Problem
在 Ubuntu 26.04（XFCE 4.20、Thunar 4.20.7，經 XRDP）上：

- doc-coauthoring 與 working-backwards 的 `.desktop`、`.sh`、`scripts/install-gui.sh` 在 Git 中為 `100644`。clone 或下載 ZIP 後不可執行，Thunar 不會啟動 `.desktop`，雙擊沒有任何反應。governed-engineering-skills 的同類檔案為 `100755`，可以啟動。
- 補上執行權限後，雙擊 doc-coauthoring 的 `.desktop` 時終端機一閃就關閉。session 記錄顯示 Thunar 交給 `xfce4-terminal` 的 `sh -c` 腳本以 `fail() { printf '%s\\n' \\` 開頭，多出反斜線。
- 原因：Thunar 讀 `Exec` 時使用原始字串，沒有先做 Desktop Entry 規範的第一層反斜線還原（GKeyFile string unescape），之後才做欄位代碼展開與 shell 引號解析。doc-coauthoring 與 working-backwards 的 `Exec` 依規範寫了兩層跳脫（例如 `\\$1`、`\\"`），在 GLib 的規範讀法下正確，在 Thunar 的讀法下變成語法錯誤（`sh: Syntax error: word unexpected (expecting "in")`），`sh` 立即結束。
- 反過來，governed-engineering-skills 的 `Exec` 使用 `\$`，這不是合法的 GKeyFile 跳脫。Thunar 可以執行，但 GLib 的 `g_key_file_get_string`／`GDesktopAppInfo` 拒絕載入，依規範讀取的啟動器可能無法執行（尚未在 GNOME 實測）。
- 既有測試只用 GLib 規範讀法解析 `Exec`，沒有涵蓋 Thunar 的讀法；真實桌面驗收也沒有在 XFCE 執行。

## Solution
1. **執行權限（已在本分支先行修正，納入本規格追認）**：doc-coauthoring 與 working-backwards 的 `.desktop`、`.sh`、`scripts/install-gui.sh` 在 Git 中改為 `100755`。新增跨套件測試，檢查三個套件 Linux 啟動檔在 Git index 中的模式，並為 doc-coauthoring、working-backwards 各加 patch changeset。
2. **不含反斜線的 `Exec`**：doc-coauthoring 與 working-backwards 的 `Exec` 改為 `python3 -c "<單行程式>" %k`。整行不含 `\`、`$`、`"`（外層引號除外）、反引號與 `%`（`%k` 除外），因此 GLib 規範讀法與 Thunar 原始讀法得到相同 argv，且通過 `desktop-file-validate`。程式把 `%k` 的本機路徑或 `file://`（含 `localhost`）URI 解碼為絕對路徑，找到同目錄的 `scripts/install-gui.sh` 後以 `sh` 取代自身執行；找不到時顯示 `Cannot locate the installation wrapper. Extract the complete package and launch it again.` 與 `Exit code: 1`，等待 Enter 後以 1 結束。
3. **缺少 Python 的行為**：兩個套件的安裝程式本來就需要 Python 3.9 以上。改用 Python 啟動後，沒有 `python3` 時改由終端機程式顯示無法執行 `python3` 的錯誤，不再顯示原本 `sh` 版本的自訂說明。
4. **governed-engineering-skills 的 `.desktop`（DEC-002）**：同樣改為不含反斜線的 `python3 -c "<單行程式>" %k`，解碼方式與 doc-coauthoring 相同，目標改為 `scripts/install-marketplace-gui.sh`（以 `sh` 執行）；找不到時顯示同樣的訊息與 `Exit code: 1` 並等待 Enter。engineering 桌面啟動器從此需要 `python3`；`.sh` 終端機入口不需要。README 的 Linux 桌面說明註明這項需求。engineering 待發布的 changeset 補充說明。
5. **測試**：在既有 desktop 測試中，同時以 GLib 規範讀法與 Thunar 原始讀法解析 `Exec`，兩者 argv 必須相同、`Exec` 不含反斜線，並以本機路徑與 `file://` URI（路徑含空格與 Unicode）實際執行到 wrapper；找不到 wrapper 時顯示訊息並以 1 結束。
6. **真實桌面驗收**：在本機 XFCE session 以 Thunar 啟動（`org.xfce.FileManager.Launch`，或使用者雙擊）doc-coauthoring 與 working-backwards 的啟動器，終端機顯示目標選單並停住。
7. **文件與 changeset**：兩個套件的 README 若描述桌面啟動行為則同步；沿用第 1 點的 patch changeset，補充本修正的說明。

## User Stories
- 在 XFCE 雙擊 doc-coauthoring 或 working-backwards 的啟動器，終端機開啟並顯示目標選單，不會閃退。
- 在依規範讀取 `.desktop` 的桌面環境，同一個啟動器仍然可以使用。

## Requirements
| ID | Requirement |
| --- | --- |
| REQ-001 | doc-coauthoring 與 working-backwards 的 Linux 啟動檔（`.desktop`、`.sh`、`scripts/install-gui.sh`）在 Git 中為可執行，三個套件的啟動檔模式由測試強制。 |
| REQ-002 | doc-coauthoring 與 working-backwards 的 `Exec` 不含反斜線，GLib 規範讀法與 Thunar 原始讀法解析出相同 argv，並通過 `desktop-file-validate`。 |
| REQ-003 | 啟動器從 `%k`（本機路徑或 `file://` URI，含空格與 Unicode）找到同目錄的 `scripts/install-gui.sh` 並執行；找不到時顯示可操作的訊息與結束碼 1，等待 Enter。 |
| REQ-004 | 只暫存本次明確檢視過的路徑；不使用 `git add -A`、不修改 consumer 分支。 |
| REQ-005 | governed-engineering-skills 的 `.desktop` 符合 REQ-002 與 REQ-003（目標為 `scripts/install-marketplace-gui.sh`），GLib 規範讀法可以載入；README 註明桌面啟動器需要 `python3`（DEC-002）。 |

## Acceptance Criteria
| ID | Criterion | Requirements | Validation Method | Expected Output / Pass condition | Evidence |
| --- | --- | --- | --- | --- | --- |
| AC-001 | 啟動檔在 Git 中可執行。 | REQ-001 | `test_linux_launcher_modes.py` 讀取 `git ls-files -s`。 | 列出的檔案皆為 `100755`。 | PASS：跨套件測試 96 項 OK（本分支先行修正）。 |
| AC-002 | 兩種讀法得到相同 argv 並能執行到 wrapper。 | REQ-002, REQ-003, REQ-005 | 更新 doc-coauthoring、working-backwards 與 governed-engineering-skills 的 desktop 測試：GLib `g_key_file_get_string` 與 `g_key_file_get_value` 各自展開 `%k` 後以 `g_shell_parse_argv` 解析；以路徑與 URI 執行；移除 wrapper 測失敗訊息；`desktop-file-validate`。 | 兩種 argv 相同、`Exec` 無反斜線；wrapper 被執行；缺 wrapper 時輸出訊息與 `Exit code: 1`、結束碼 1；validate 通過。 | PASS：新增 `test_linux_desktop_entries.py`（三個套件；規範與原始兩種讀法 × 路徑、`file://`、`file://localhost`，路徑含空格、中文、`&`、`$`；空字串、相對路徑、遠端 URI、缺 wrapper 在 EOF 下輸出訊息、`Exit code: 1`、無 traceback）4 項 OK；同一組檢查套用到修改前的三個檔案時全部失敗（doc、working-backwards 原始值含反斜線且與規範讀法不同；engineering 無法被 GLib 載入）。 |
| AC-003 | 真實 XFCE 桌面啟動。 | REQ-002, REQ-003, REQ-005 | 在本機 XFCE session 以 Thunar 啟動三個套件的 `.desktop`。 | 終端機顯示目標選單並停住。 | PASS（Thunar）：三個修正後 `.desktop` 的副本放在含空格與中文的路徑，加上 XFCE 信任標記後以 `org.xfce.FileManager.Launch` 由 Thunar 4.20.7 啟動，三個 wrapper 都被執行；修改前的 doc-coauthoring 以同法啟動時 wrapper 未被執行。使用者雙擊實際套件：PASS（使用者確認 doc-coauthoring 啟動器顯示選單，不再閃退）。GNOME、KDE：NOT RUN。 |
| AC-004 | 既有驗證不退步。 | REQ-004 | 跨套件 unittest；engineering distribution 測試、`validate_distribution.py`、`version_governance.py check`、`rehearse`；doc-coauthoring、working-backwards `release.py check`；`git diff --cached --stat`。 | 全部通過；暫存範圍只有本次變更。 | PASS：跨套件 100 項 OK（3 項略過）；engineering distribution 50 項 OK（2 項 Windows 略過）；`validate_distribution.py`、`version_governance.py check`、`rehearse` PASS；doc-coauthoring、working-backwards `release.py check` 通過；layout 檢查 PASS（已登記本 SPEC）。暫存範圍於 commit 前檢查。 |

## Relationships
| Source | Relation | Target |
| --- | --- | --- |
| REQ-002 | refines | SPEC-0065 |
| REQ-003 | refines | SPEC-0065 |
| REQ-005 | refines | SPEC-0014 |

## Out of Scope
- 不改安裝程式本身（`install.py`、`install-gui.sh`、`Install * .sh`）的行為。
- 不在 GNOME 或 KDE 做真實桌面驗收；未實測的桌面環境記為 NOT RUN。
- 不改 Windows 啟動器。

## Decisions
| ID | Decision | Source |
| --- | --- | --- |
| DEC-001 | 先行修正的執行權限（REQ-001）納入本規格追認。 | assistant:retroactive-launcher-modes |
| DEC-002 | Q-001 採選項 1：governed-engineering-skills 的 `.desktop` 一併改為不含反斜線的 `python3` 寫法。 | user:q-001-engineering-desktop |
| DEC-003 | 使用者檢視第 2 版規格後明確指示「開始執行」。 | user:start-execution-rev2 |

## Open Decisions
None.

## Routing/Gates
使用者已指示「開始執行」（DEC-003），已在 fix/linux-launcher-executable 分支實作並登記到 `.github/validation/layout.yaml`，使用者雙擊驗收通過。

- Spec review: PASS — revision 4 evidence covers AC-001 through AC-004 and traces to REQ-001 through REQ-005 with no uncovered requirements or scope creep; GNOME and KDE desktop launches remain NOT RUN.

## Discussion Context
### DISC-001: Thunar 雙擊閃退
- **Situation:** 使用者在 XFCE 雙擊 `Install Doc Coauthoring.desktop`，終端機閃退。session 記錄、Thunar 原始讀法模擬（`sh -n` 語法錯誤）與以 `org.xfce.FileManager.Launch` 啟動受信任副本，都重現 wrapper 沒有被執行。不含反斜線的 `python3 -c` 原型通過 `desktop-file-validate`，兩種讀法 argv 相同，以 Thunar 實際啟動時執行到 wrapper（路徑含空格與中文）。
- **User answer:** `我點選Install Doc Coauthoring.desktop，terminal閃退`
- **Resulting impact:** REQ-002、REQ-003；AC-002、AC-003。

### DISC-002: engineering 啟動器是否一併修改
- **Situation:** engineering 的 `Exec` 使用單層 `\$`，Thunar 可執行，GLib 規範讀法拒絕載入；使用者詢問 engineering 為何現在可以啟動，說明後回答 Q-001。
- **User answer:** `1, engirneering 也一起改`
- **Resulting impact:** DEC-002；REQ-005；AC-002、AC-003、AC-004 範圍擴及 engineering；Solution 第 4 點。

## Revision History
| Revision | Date | Change |
| --- | --- | --- |
| 1 | 2026-12-15 | 草稿：記錄 Thunar 原始讀法造成閃退的原因與原型結果，追認啟動檔執行權限，Q-001 待決。 |
| 2 | 2026-12-15 | Q-001 採選項 1（DEC-002）：新增 REQ-005，engineering `.desktop` 一併改寫；無待決事項。 |
| 3 | 2026-12-15 | 開始執行（DEC-003）；三個 `.desktop` 改為不含反斜線的 `python3` 啟動，新增雙讀法測試，記錄 AC-002、AC-004 PASS 與 AC-003 的 Thunar 證據。 |
| 4 | 2026-12-15 | 使用者雙擊實際套件驗收通過，AC-003 PASS；狀態改為 implemented。 |
