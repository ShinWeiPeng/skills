---
spec_id: SPEC-0086
title: test_doc_install 改名資料夾偶發 WinError 5
status: implemented
---

# test_doc_install 改名資料夾偶發 WinError 5

## Problem

`.github/tests/flows/plugin-integration/monorepo/test_doc_install.py` 在 Windows 上偶爾有 1 到 2 個測試失敗。
錯誤是 `PermissionError [WinError 5] 存取被拒`，發生在 installer 改名資料夾的時候。
這讓整套測試結果不可信，例如 SPEC-0085 的全量測試就被它打斷。
成功的樣子：測試在這台開發機上穩定通過，不再因為這個原因失敗。

### 診斷證據（2026-12-22）

- 已確認：兩個失敗點都是「檔案剛寫好，馬上用 `os.replace` 改名所在的資料夾」。
  - `doc-coauthoring/scripts/install.py:389`：`write_files` 寫完暫存資料夾後，改名為 `versions/<版本>`。
  - `doc-coauthoring/scripts/install.py:330`：`copytree` 複製出 `<target>-new` 後，改名為使用中的 skill 資料夾。
- 已確認：不跑測試，只做「複製 skill 資料夾，立刻改名」，每個位置 1000 次：
  - 倉庫內 `.test-tmp/`：6 到 11 次失敗。
  - 倉庫內、被 git 忽略的 `validation/`：9 次失敗。
  - `%TEMP%`、`C:\Users\hugo_peng\` 下、`C:\` 下：各 0 次。
  - Claude 有監看、但不是 git 倉庫的資料夾：0 次。
  - 全新、沒有任何工具開過的 git 倉庫：0 次。
- 已確認：每次失敗後等 5 ms 第一次重試就成功。鎖最長 11 ms。
- 已確認：工作樹乾淨、installer 沒改，完整測試 8 次也有 2 次失敗。「改了 installer 才會失敗」的說法不成立。
- 已確認：持有倉庫根目錄 handle 的程式有 TGitCache.exe、數個 claude.exe、explorer.exe。
- 已確認（DEC-002 的確認實驗）：鎖檔的是 TGitCache.exe（TortoiseGit 狀態快取）。它在收到變更通知後短暫打開新檔案，資料夾因此不能改名。
  - 暫停 TGitCache：倉庫內 0 / 2000；完整測試 8 / 8 次通過（20 到 25 秒）。
  - 重新啟動 TGitCache（對照組）：倉庫內 3 / 1000、2 / 1000，失敗又出現。
  - TGitCache 已重新啟動，維持使用者原本的環境。
- 已確認：`working-backwards/scripts/install.py` 也有同樣的「寫完立刻改名」寫法（第 342、401 行等）。

### 補充證據：working-backwards 測試（2026-12-22，來自 SPEC-0085 工作階段）

- 已確認（另一工作階段回報）：`test_working_backwards_install.py` 的 `test_install_writes_no_hook_and_keeps_other_settings` 在 SPEC-0085 全量測試失敗 1 次，單獨跑 3 次失敗 1 次，之後 8 次通過。
- 已確認：這個測試的 `cli()` 用 `subprocess.run(..., text=True, capture_output=True, encoding="utf-8")`。子行程在 Windows 用 cp950 寫 stderr；「存取被拒。」用 UTF-8 解碼失敗，讀取執行緒當掉，`stderr` 變成 `None`，`result.stdout + result.stderr` 丟出 `TypeError`，真正的錯誤被藏起來。用最小腳本重現過。
- 推論：被藏起來的錯誤就是同一個 WinError 5（同樣在倉庫內 `.test-tmp/`、同樣的「寫完立刻改名」）。

## Solution

1. 兩個 installer 各自加一個重試函式，例如 `replace_with_retry(source, destination)`。它呼叫 `os.replace`，遇到 `PermissionError` 時等 10、20、40、80、160、320、640 ms 再試，最多嘗試 8 次。
2. 把兩個 installer 裡所有的 `os.replace` 改成呼叫這個函式：啟用新版、搬開舊版、失敗回復、版本庫改名、`state.json` 與 settings 寫入、working-backwards 的解除安裝。
3. 先寫會失敗的回歸測試（mock 注入暫時性與永久性 `PermissionError`，等待用 mock 取代），再改程式讓它通過。
4. 兩個套件各加一個 patch changeset。
5. `test_working_backwards_install.py` 的 `cli()` 設 `PYTHONIOENCODING=utf-8`，先寫能重現 `TypeError` 的測試再修。
6. 把這次改到的 4 個檔案（兩個 installer、兩個測試檔）的舊 ruff 問題與格式全部清乾淨，設定照 SPEC-0083 DEC-009 與 SPEC-0085：ruff 預設規則、行寬 100、`target-version py311`；`ruff format` 行寬 100；mypy 預設規則、`python_version 3.11`。不新增設定檔（設定檔歸 SPEC-0085）。
   - I001（4 處）：排序 import。
   - PLW1510（11 處）：`subprocess.run` 明寫 `check=False`，行為不變，因為呼叫端本來就自己看 `returncode`。
   - SIM117（5 處）：巢狀 `with` 合成一個。
   - PLC0206（1 處）：改用 `.items()`。
   - TRY004（3 處，working-backwards 讀 settings 的型別檢查）：`ValueError` 改 `TypeError`；`main()` 本來就接 `TypeError`，使用者看到的訊息不變。
   - 格式：`ruff format` 這 4 個檔（共 51 處）。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 根本原因記為「倉庫監看程式（最可能是 TGitCache.exe）短暫持有剛寫好的檔案，資料夾改名被拒」。不再停掉 TGitCache 去確認是哪一支程式。 |
| DEC-002 | 由 Claude 暫停 TGitCache.exe，在倉庫內重跑 1000 次「寫檔後立刻改名」，確認是不是它鎖檔；結果更新到根本原因。取代 DEC-001 中「不再確認」的部分。 |
| DEC-003 | 根本原因已確認：TGitCache.exe 短暫持有剛寫好的檔案（最長約 11 ms），`os.replace` 改名資料夾因此得到 WinError 5。取代 DEC-001。 |
| DEC-004 | 修法：installer 改名遇到暫時性 `PermissionError` 時短暫等待後重試，有次數與總時間上限；用 mock 注入暫時錯誤做確定性回歸測試。不改測試暫存位置。 |
| DEC-005 | 範圍：`doc-coauthoring/scripts/install.py` 和 `working-backwards/scripts/install.py` 都加重試，各自實作，不抽共用；兩個套件各自一個 changeset。 |
| DEC-006 | 重試規則：包住每一個 `os.replace`（啟用、回復舊版、版本庫、`state.json`、settings），只重試 `PermissionError`；10 ms 起倍增，最多 8 次，總等待約 1.3 秒；用完丟出原本的錯誤，由現有回復流程處理。 |
| DEC-007 | `test_working_backwards_install.py` 的 `cli()` 執行子行程時設定 `PYTHONIOENCODING=utf-8`，讓失敗訊息完整顯示，不再被 `TypeError` 蓋掉。只改測試，不需 changeset。 |
| DEC-008 | 這次改到的 4 個檔案，舊的 ruff 問題（24 個）與格式（51 處）全部清乾淨，不只保證新程式碼；不改行為。可能與 SPEC-0085 改到同樣的行而衝突，合併時處理。 |

## Discussion

### Q-001: 要不要暫停 TGitCache.exe 來確認是誰鎖檔？

- **Options:** (1) 讓我暫停 TGitCache 跑 1000 次迴圈，代價是檔案總管的 git 圖示暫時消失、之後重新掃描；(2) 使用者自己關掉後通知我，代價是要自己操作並記得改回；(3) 不確認，直接寫 SPEC，代價是鎖檔的程式只是推論，但修法不受影響
- **Answer:** 不確認，直接寫 SPEC
- **Result:** DEC-001
- **Revised answer (2026-12-22):** 你處理確認
- **Result:** DEC-002

### Q-002: 要怎麼修？

- **Options:** (1) installer 改名遇到暫時性 `PermissionError` 就短暫等待後重試（有次數與總時間上限），加 mock 注入錯誤的確定性測試；代價是改產品程式、要 changeset 並發新版，好處是使用者電腦有 TortoiseGit、防毒或同步程式時也不會失敗；(2) 只把測試暫存從倉庫內 `.test-tmp/` 移到 `%TEMP%`，代價是使用者端風險被藏起來；(3) 兩個都做，代價是改動最多；(4) 不修只記錄，代價是完整測試仍約 25% 機率失敗
- **Answer:** Installer 重試
- **Result:** DEC-004

### Q-003: 重試要套用到哪些 installer？

- **Options:** (1) doc-coauthoring 和 working-backwards 兩個都改，代價是兩個套件各一個 changeset、各發一次新版，好處是行為一致；(2) 只改 doc-coauthoring，代價是 working-backwards 留著同樣風險；(3) 抽成共用重試函式，代價是套件各自發佈，共用程式碼要重複打包或新增依賴
- **Answer:** 兩個 installer 都改
- **Result:** DEC-005

### Q-004: 重試的範圍與上限怎麼定？

- **Options:** (1) 各自加小函式包住所有 `os.replace`（啟用、回復舊版、版本庫、`state.json`），只重試 `PermissionError`，10 ms 起倍增、最多 8 次、總等待約 1.3 秒，用完丟出原本錯誤，代價是失敗時最多多等約 1.3 秒；(2) 同範圍但固定 50 ms、最多 5 次（約 0.25 秒），代價是較慢的防毒掃描可能仍失敗；(3) 只包兩個已觀察到的失敗點，代價是回復舊版遇到同樣的鎖會留下半套狀態
- **Answer:** 全部改名、倍增等待
- **Result:** DEC-006

### Q-005: working-backwards 測試把錯誤訊息藏起來，要不要一起修？

- **Options:** (1) `cli()` 設 `PYTHONIOENCODING=utf-8`，失敗訊息連中文都完整顯示，代價是只改測試、不用 changeset；(2) 加 `errors="replace"`，代價是中文變亂碼；(3) 不修，代價是以後含中文的失敗訊息仍被 `TypeError` 蓋掉
- **Answer:** 設 PYTHONIOENCODING
- **Result:** DEC-007

### Q-006: 改到的檔案原本就有 ruff 與格式問題，要怎麼處理？

- **Background:** `delivery-quality-gate` 檢查時，這 4 個檔案原本就有 24 個 ruff 問題、51 處格式不符，mypy 為 0；這次的改動沒有新增任何問題。SPEC-0085 正在全 monorepo 清這些。
- **Options:** (1) 只保證這次新加的程式碼乾淨，舊問題留給 SPEC-0085，代價是這 4 個檔暫時仍有舊問題，但不會跟 SPEC-0085 衝突；(2) 這 4 個檔案全部清乾淨，代價是要改 SPEC、重新「開始執行」，而且幾乎一定跟 SPEC-0085 的工作樹衝突
- **Answer:** 這 4 個檔案全部清乾淨
- **Result:** DEC-008

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | `doc-coauthoring/scripts/install.py` 的每一個 `os.replace` 都經過一個重試函式：遇到 `PermissionError` 時等待後重試，等待從 10 ms 起倍增，最多嘗試 8 次（總等待約 1.3 秒）。 |
| REQ-002 | `working-backwards/scripts/install.py` 的每一個 `os.replace` 都經過同樣規則的重試函式，在該檔案內各自實作。 |
| REQ-003 | 8 次都失敗時丟出最後一次的原始 `PermissionError`；其他 `OSError` 不重試、立刻丟出。現有的失敗回復與錯誤訊息行為不變。 |
| REQ-005 | `test_working_backwards_install.py` 的 `cli()` 在子行程失敗且訊息含中文時，斷言訊息顯示完整的 stdout 與 stderr，不丟出 `TypeError`。 |
| REQ-006 | 兩個 installer 與兩個測試檔：`ruff check --isolated --line-length 100 --target-version py311` 零問題、`ruff format --isolated --line-length 100 --check` 通過、`mypy --python-version 3.11` 逐檔零錯誤；全部測試照舊通過。 |
| REQ-004 | 兩個套件各加一個 patch 等級的 changeset，說明修正了 Windows 上改名被暫時鎖住而安裝失敗的問題。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | 用 mock 讓 doc-coauthoring 的 `os.replace` 前 2 次丟出 `PermissionError`，安裝與啟用仍成功，`state.json` 和使用中的 skill 正確。 | 開發機 | `test_doc_install.py` 新增的回歸測試，先紅後綠 | PASS 2026-12-22：`test_doc_install.test_briefly_locked_rename_is_retried` 修正前紅（`[WinError 5] Access is denied`，回傳 1），修正後綠；等待 [0.01, 0.02]。 |
| AC-002 | REQ-002 | 用 mock 讓 working-backwards 的 `os.replace` 前 2 次丟出 `PermissionError`，安裝仍成功。 | 開發機 | `test_working_backwards_install.py` 新增的回歸測試，先紅後綠 | PASS 2026-12-22：`test_working_backwards_install.test_briefly_locked_rename_is_retried` 修正前紅（WinError 5），修正後綠。 |
| AC-003 | REQ-001, REQ-003 | `os.replace` 一直丟出 `PermissionError` 時，doc-coauthoring 共嘗試 8 次後回傳 1，錯誤訊息帶原本的 WinError，先前的使用中版本保持不變；等待用 mock 取代，不真的睡眠。 | 開發機 | `test_doc_install.py` 新增測試 | PASS 2026-12-22：`test_doc_install.test_lasting_lock_stops_after_eight_attempts_and_keeps_previous_state` 綠：8 次、7 次等待 0.01→0.64、home 快照不變；把上限改 3 的突變會讓它變紅。訊息比對 `Access is denied`，Windows 另比對 `WinError 5`（Linux CI 沒有 WinError，由審查發現後修正）。 |
| AC-004 | REQ-002, REQ-003 | working-backwards 在同樣情況下也是嘗試 8 次後失敗，先前狀態保持不變。 | 開發機 | `test_working_backwards_install.py` 新增測試 | PASS 2026-12-22：`test_working_backwards_install.test_lasting_lock_stops_after_eight_attempts_and_keeps_previous_state` 修正前紅（呼叫 1 次而非 8 次），修正後綠。 |
| AC-005 | REQ-003 | 非 `PermissionError` 的 `OSError`（現有的 Injected 失敗測試）只呼叫一次就失敗，現有測試全部照舊通過。 | 開發機 | 跑兩個測試檔的全部測試 | PASS 2026-12-22：兩個測試檔的 `test_other_rename_errors_are_not_retried` 綠（呼叫 1 次、不睡）；把 `except PermissionError` 改成 `except OSError` 的突變讓 doc 版變紅。現有 Injected 測試照舊通過。 |
| AC-006 | REQ-001, REQ-002 | 在 TGitCache.exe 執行中的這台開發機上，`test_doc_install.py` 連跑 8 次全部通過（修正前同條件 2 / 8 失敗）。 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_doc_install.py" -v` 跑 8 次 | PASS 2026-12-22：TGitCache.exe 執行中，最終程式碼 `test_doc_install.py` 連跑 8 / 8 OK（26 tests，約 29 秒）；修正前同條件 2 / 8 失敗。 |
| AC-008 | REQ-005 | 讓 `cli()` 執行一個寫出中文錯誤並回傳 1 的情境，斷言失敗訊息包含完整中文 stderr，`result.stderr` 不是 `None`。 | 開發機 | `test_working_backwards_install.py` 新增測試，先紅後綠 | PASS 2026-12-22：`test_cli_failure_shows_localized_operating_system_errors` 斷言 stderr 含作業系統自己給的中文錯誤「當檔案已存在時，無法建立該檔案。」；拿掉 `PYTHONIOENCODING` 時紅（`TypeError`），加回後綠。 |
| AC-009 | REQ-006 | 4 個檔案 ruff 零問題、format 檢查通過、mypy 逐檔零錯誤；兩個測試檔全部測試通過。 | 開發機 | `py -3 -m ruff check --isolated --line-length 100 --target-version py311 <4 檔>`、`py -3 -m ruff format --isolated --line-length 100 --check <4 檔>`、`py -3 -m mypy --python-version 3.11 --follow-imports=silent <每個檔>`、兩個測試檔的 unittest | PASS 2026-12-22：4 個檔 `ruff check` All checks passed、`ruff format --check` 4 files already formatted、mypy 逐檔 no issues；`test_doc_install` 26 OK、`test_working_backwards_install` 16 OK。另加 `test_settings_with_unexpected_types_stop_before_any_change` 守住 TypeError 改動。 |
| AC-007 | REQ-004 | 兩個套件各有一個 patch changeset，版本流程檢查通過。 | 開發機 | 各套件的 changeset 檢查與 `python -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py" -v` | PASS 2026-12-22：兩個套件 `release.py check`、`assemble`、`validate` 通過；`py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py"` 116 tests OK（skipped=7）。 |

## Out of Scope

- 不改 TortoiseGit 或任何系統、安全設定。
- 不改測試暫存位置（仍用倉庫內 `.test-tmp/`）。
- 除了 `test_working_backwards_install.py` 的 `cli()`，不改其他測試的子行程編碼設定。
- 不改 `discussion-picker-hook` 和 `governed-engineering-skills` 的 installer。
- 不把重試抽成跨套件共用的程式碼。
- 不動 spec-0083、spec-0084、spec-0085 的工作樹。

## Revision History

- 2026-12-22: 建立 SPEC，記錄診斷證據與 Q-001 的回答，提出 Q-002。
- 2026-12-22: Q-001 改答「你處理確認」；暫停／重啟 TGitCache 的實驗確認根本原因（DEC-002、DEC-003）。
- 2026-12-22: 記錄 Q-002 到 Q-004 的回答（DEC-004 到 DEC-006），補上 Solution、Requirements、Acceptance Criteria。
- 2026-12-22: 加入 SPEC-0085 工作階段回報的 working-backwards 測試證據；記錄 Q-005 回答（DEC-007、REQ-005、AC-008）。
- 2026-12-22: 使用者確認 SPEC，狀態改為 confirmed；尚未「開始執行」。
- 2026-12-22: 開始執行後，`delivery-quality-gate` 發現 4 個檔案原本就有 ruff 與格式問題；記錄 Q-006（DEC-008、REQ-006、AC-009、Solution 第 6 步），狀態改回 working，需重新確認與「開始執行」。
- 2026-12-22: 使用者確認 Q-006 後的 SPEC 並說「開始執行」，狀態改為 confirmed。
- 2026-12-22: 交付：補上 AC-001～AC-009 證據；依程式碼審查修正 Linux CI 上的 WinError 斷言、AC-008 改為比對中文錯誤、補 working-backwards 的 AC-005 測試、常數改名 `REPLACE_FIRST_WAIT_SECONDS`、working-backwards release-intent 補「解除安裝」；狀態改為 implemented。
- 2026-12-22: PR #92 的 Governance CI 被架構 release gate 擋下：`.github/validation/layout.yaml` 沒更新兩個測試檔的 sha256（DEP006），也沒登記本 SPEC（LAY001）。已補上，本機 release gate 回到 PASS: VERIFIED。不改需求與驗收。
