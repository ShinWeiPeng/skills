---
spec_id: SPEC-0090
title: doc-coauthoring 發佈測試改名偶發 WinError 5
status: implemented
---

# doc-coauthoring 發佈測試改名偶發 WinError 5

## Problem

跑完整 monorepo 測試時，`test_doc_release.DocReleaseTests.test_build_is_deterministic_and_validation_rejects_artifact_drift` 偶爾失敗。
錯誤是 `[WinError 5] 存取被拒`，發生在把暫存資料夾改名成 `dist/doc-coauthoring-release` 的時候。
重跑就通過，但讓完整測試的結果不可信。
成功的樣子：完整測試在這台開發機上不再因為這個原因失敗。

### 已知證據（2026-12-23）

- 已確認：SPEC-0089 交付期間，完整測試約 5 次中有 2 次失敗；另有一次是審查子代理跑的。每次單獨重跑都通過。
- 已確認：失敗訊息是 `'...\.test-tmp\doc-release-contract-*\doc-coauthoring\dist\.doc-coauthoring-stage-*\doc-coauthoring-release' -> '...\dist\doc-coauthoring-release'`。
- 已確認：失敗的程式是 `doc-coauthoring/scripts/release.py` 的 `replace_generated`：先 `shutil.rmtree` 舊的 `dist/<套件>-release`，再把剛寫好的暫存資料夾 `Path.replace` 過去。
- 已確認：`working-backwards/scripts/release.py` 的 `replace_generated` 是同樣的寫法；`.github/scripts/prepare_validation.py:56` 也有 `os.replace(stage, target)`。
- 已確認：SPEC-0086 查出 TortoiseGit 狀態快取（TGitCache.exe）會短暫打開 repo 內剛寫好的檔案（最長約 11 ms），資料夾因此不能改名；SPEC-0086 只在兩個安裝程式加了重試（`replace_with_retry`：10 ms 起倍增，最多 8 次）。
- 已確認：TGitCache.exe 目前在執行。

### 重現嘗試（2026-12-23，全部 0 次失敗）

- 兩個發佈測試（doc 的上述測試、working-backwards 的 `test_publication_has_no_plugin_or_marketplace_files`）各單獨跑 30 次：0 次。
- 拋棄式迴圈：在 repo 的 `.test-tmp/` 建暫存 root，複製套件的 `skills/` 到暫存資料夾，立刻呼叫真正的 `replace_generated`：
  - doc-coauthoring 300 次、working-backwards 300 次：0 次。
  - 暫存 root 先 `git init`：doc-coauthoring 500 次：0 次。
  - 同時開兩個行程在 `.test-tmp/` 大量建檔刪檔加壓：兩個套件各 400 次：0 次。
- 完整 monorepo 測試在乾淨的 spec-0090 工作樹連續跑 10 次（DEC-002）：10 次全部 OK（skipped=7），0 次 WinError 5。
- 架構閘門掃描 repo 的同時跑 doc-coauthoring 改名迴圈 400 次：0 次。
- 回顧 SPEC-0089 的兩次失敗：發生時同一個工作樹裡另有程式在跑（架構閘門，或審查子代理的另一套測試）；單獨重跑都通過。推論：鎖檔需要同時有其他程式讀寫 repo 內的檔案，但這次也沒能證實。
- 推論：只在完整測試的負載下出現，單獨或加壓迴圈都重現不了；原因很可能仍是 TGitCache（與 SPEC-0086 同一個訊息、同一種「寫完立刻改名」），但這次沒有直接證據。

## Solution

1. `doc-coauthoring/scripts/release.py` 與 `working-backwards/scripts/release.py` 各加一個重試函式（例如 `replace_with_retry(source, destination)`，寫法與 SPEC-0086 的安裝程式相同）：改名遇到 `PermissionError` 時等 10、20、40、80、160、320、640 ms 再試，最多嘗試 8 次；用完丟出原本的錯誤。
2. 兩個 `replace_generated` 的最後一步改用這個函式；路徑檢查（`guarded_path`）照舊在改名前做。
3. 先寫會失敗的回歸測試（mock 注入暫時性與永久性 `PermissionError`，等待用 mock 取代，不真的睡眠），再改程式讓它通過。
4. 兩個套件各加一個 patch changeset，更新 `release-intent.json`。
5. 更新 `.github/validation/layout.yaml` 的雜湊（如有需要），登記 SPEC-0090。
6. 修完後依 DEC-002 再跑完整測試 10 次，記錄結果。
7. 照 DEC-005 清理 4 個檔案（SPEC-0085 設定：ruff 預設規則、行寬 100、py311；ruff format 行寬 100）：
   - I001（4 處）：排序 import。
   - PLW1510（3 處，測試的 `subprocess.run`）：明寫 `check=False`，呼叫端本來就自己看 `returncode`，行為不變。
   - TRY004（2 處，`yaml_mapping` 的型別檢查）：`ValueError` 改 `TypeError`；`main()` 本來就接 `TypeError`，使用者看到的訊息不變，程式內也沒有只接 `ValueError` 的地方。
   - 格式：4 個檔案整檔 `ruff format`。

## Out of Scope

- 不改測試暫存資料夾的位置（SPEC-0086 DEC-004 已決定）。
- 不改 `replace_generated` 前面的 `rmtree`、changeset 搬移、`prepare_validation.py` 的改名（DEC-004）。
- 改名一直失敗時，舊的 `dist/<套件>-release` 已在前一步刪掉，這是原本就有的行為，不在這次處理。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 用 ask-matt 討論這個 SPEC。 |
| DEC-002 | 在背景把完整 monorepo 測試跑 10 次，記錄每次失敗的測試與訊息，量出失敗率；修完後再跑 10 次比較。 |
| DEC-003 | 照 SPEC-0086 的做法加預防性重試：遇到 `PermissionError` 等 10 ms 起倍增、最多嘗試 8 次，用完丟出原本的錯誤；用 mock 注入鎖檔與等待做確定性測試。兩個套件各自實作、各加一個 patch changeset（套件規則）。 |
| DEC-004 | 只包 `replace_generated` 裡把暫存資料夾改名成 `dist/<套件>-release` 的那一步；前面的 `rmtree`、changeset 搬移、`prepare_validation.py` 都不改。 |
| DEC-005 | 改到的 4 個檔案（兩個 `release.py`、兩個發佈測試）照 SPEC-0085 的設定完全清乾淨：ruff 問題歸零、整檔 `ruff format`，不改行為；不新增設定檔（設定檔歸 SPEC-0085）。與 SPEC-0085 會改到同樣的行，合併時處理衝突。 |

## Discussion

### Q-000: 這個 SPEC 用哪個 skill 討論？

- **Options:** (1) ask-matt；(2) working-backwards；(3) doc-coauthoring
- **Answer:** 採用 1（ask-matt）
- **Result:** DEC-001

### Q-001: 重現不了，接下來要怎麼做？

- **Options:** (1) 背景反覆跑完整測試量出失敗率；(2) 不重現，直接照 SPEC-0086 加重試；(3) 先不修
- **Answer:** 採用 1
- **Result:** DEC-002

### Q-002: 量測沒有重現失敗，要怎麼處理？

- **Options:** (1) 照 SPEC-0086 加預防性重試並用 mock 做確定性測試；(2) 結案不修；(3) 加壓再量 20 次
- **Answer:** 採用 1
- **Result:** DEC-003

### Q-003: 重試要包住哪些地方？

- **Options:** (1) 只包 `replace_generated` 的改名；(2) 再加前面的 `rmtree`；(3) 四個位置全部包
- **Answer:** 採用 1（只包 A）
- **Result:** DEC-004

### Q-004: 改到的 4 個檔案原本就有 9 項 Lint 問題，要怎麼處理？

- **來源：** 開始執行後的 delivery-quality-gate（既有警告問題）。
- **事實：** 用 SPEC-0085 的設定（ruff 預設規則、行寬 100、py311；ruff format 行寬 100；mypy 預設）：
  - `doc-coauthoring/scripts/release.py`、`working-backwards/scripts/release.py`：各 I001 一項、TRY004 一項；format 分別 13、11 處。mypy 通過。
  - `test_doc_release.py`：I001、PLW1510 各一項；format 4 處。`test_working_backwards_release.py`：I001 一項、PLW1510 兩項；format 4 處。mypy 通過。
  - 這次修改沒有增加任何一項。SPEC-0085 的 commit 也改了這 4 個檔案。
- **Options:** (1) 留給 SPEC-0085；(2) 這次把 4 個檔案完全清乾淨；(3) 整個 repo 一起清
- **Answer:** 採用 2
- **Result:** DEC-005

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | doc-coauthoring 的 `replace_generated` 改名遇到暫時性的 `PermissionError` 時，短暫等待後重試，成功就繼續。 |
| REQ-002 | working-backwards 的 `replace_generated` 同樣會重試。 |
| REQ-003 | 一直被鎖時，最多嘗試 8 次（等待 10 ms 起倍增，共 7 次等待），然後丟出原本的 `PermissionError`。 |
| REQ-004 | 不破壞現有功能：monorepo 全部測試、兩個套件的發佈檢查、架構閘門都通過；兩個套件各有 patch changeset。 |
| REQ-005 | 改到的 4 個檔案用 SPEC-0085 的設定檢查：ruff 0 項、`ruff format --check` 通過、mypy 通過；行為不變。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | 用 mock 讓 doc-coauthoring 的改名前 2 次丟出 `PermissionError`，`replace_generated` 仍成功，`dist/doc-coauthoring-release` 是新內容，等待依序是 0.01、0.02 秒。修改前紅、修改後綠。 | 開發機 | `test_doc_release.py` 新增測試 | PASS 2026-12-23：`test_doc_release.test_briefly_locked_output_rename_is_retried` 在 origin/main 的 `release.py` 上紅（第一次 `PermissionError` 就丟出），修改後綠：呼叫 3 次、等待 [0.01, 0.02]、帶 `.generated-*` 標記的舊輸出被新內容取代。 |
| AC-002 | REQ-002 | working-backwards 同樣情況下也成功。修改前紅、修改後綠。 | 開發機 | `test_working_backwards_release.py` 新增測試 | PASS 2026-12-23：`test_working_backwards_release.test_briefly_locked_output_rename_is_retried` 修改前紅、修改後綠，檢查同 AC-001。 |
| AC-003 | REQ-001, REQ-002, REQ-003 | 改名一直丟出 `PermissionError` 時，兩個套件都嘗試 8 次、等待 0.01 到 0.64 秒共 7 次，然後丟出 `PermissionError`；不真的睡眠。 | 開發機 | 兩個測試檔各新增一個測試 | PASS 2026-12-23：兩個套件的 `test_lasting_output_lock_stops_after_eight_attempts` 修改前紅（只呼叫 1 次）、修改後綠：8 次嘗試、等待 0.01→0.64 共 7 次、丟出的就是最後一次注入的那個 `PermissionError`（`assertIs`）；等待用 mock，不真的睡眠。 |
| AC-004 | REQ-004 | monorepo 全部測試、兩個套件的 `release.py check`、架構 release gate 都通過；修完後完整測試連跑 10 次，記錄結果（DEC-002）。 | 開發機 | `py -3 -m unittest discover ...`、`release.py check`、architecture gate、10 次迴圈 | PASS 2026-12-23：修改前完整測試 10 次全 OK（skipped=7，0 次 WinError 5）；修改後 10 次中 9 次 OK，第 7 次的 2 個失敗是新測試在我暫時換回舊版 `release.py` 驗證「修改前紅」的那幾秒跑到（`1 != 8`），補跑 1 次乾淨的完整測試 OK（126 個，skipped=7）；兩個套件 `release.py check` 通過；architecture release gate `PASS: VERIFIED`（code review 發現 `test_working_backwards_release.py` 的動態載入未登記會觸發 DEP006，已在 `layout.yaml` 補上）。 |
| AC-005 | REQ-005 | 4 個檔案 `ruff check`、`ruff format --check`、`mypy`（SPEC-0085 設定）全部通過；清理後兩個發佈測試檔全部通過，完整測試結果不比清理前差。 | 開發機 | ruff／mypy 指令、`py -3 -m unittest` | PASS 2026-12-23：4 個檔案用 SPEC-0085 設定 `ruff check` 0 項（修改前 9 項）、`ruff format --check` 通過、mypy 全通過；兩個發佈測試檔 16 個測試 OK；行尾維持原樣（`test_doc_release.py` CRLF、其餘 LF）。 |

## Revision History

- 2026-12-23: 建立 SPEC，記錄已知證據與重現嘗試；記錄 Q-000 的回答，提出 Q-001。
- 2026-12-23: 記錄 Q-001 的回答「採用 1」（DEC-002），開始量測。
- 2026-12-23: 記錄完整測試 10 次與加壓迴圈的量測結果（皆 0 次失敗），提出 Q-002。
- 2026-12-23: 記錄 Q-002 的回答「採用 1」（DEC-003），提出 Q-003。
- 2026-12-23: 記錄 Q-003 的回答「只包 A」（DEC-004），補上 Solution、Requirements、Acceptance Criteria；討論完成，等使用者確認。
- 2026-12-23: 使用者看過完整 SPEC 後兩次回覆「開始執行」（第二次是在被告知需要先確認之後），視為確認 SPEC 並授權執行；狀態改為 confirmed。
- 2026-12-23: 開始執行後 delivery-quality-gate 發現 4 個檔案原本就有 9 項 Lint 問題與格式差異；記錄 Q-004 的回答「採用 2」（DEC-005、REQ-005、AC-005、Solution 第 7 步），狀態改回 working，需重新確認與「開始執行」。
- 2026-12-23: 使用者確認修訂版 SPEC，狀態改為 confirmed；需要新的「開始執行」。
- 2026-12-23: 完成實作；code review 後補登記 `test_working_backwards_release.py` 的動態載入、常數移到檔頭、加強測試（舊輸出被取代、丟出原本的錯誤）。說明：`replace_generated` 在 assemble 被呼叫兩次（`dist/<套件>` 與 `dist/<套件>-release`），依 Solution 2 兩者都會重試，DEC-004 的「`dist/<套件>-release`」指的是同一個函式。記錄 AC 證據，狀態改為 implemented。
