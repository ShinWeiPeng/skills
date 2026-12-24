---
spec_id: SPEC-0084
title: Windows 安裝程式的錯誤訊息不再被折行
status: implemented
---

# Windows 安裝程式的錯誤訊息不再被折行

## Problem

`test_windows_installer_claude_target_uses_claude_plugin_commands` 在乾淨的 `origin/main` 上失敗（SPEC-0083 交付檢查時發現，見 SPEC-0083 DEC-010）。

事實：

- 失敗的斷言在 `governed-engineering-skills/tests/flows/plugin-integration/distribution/test_cross_platform_marketplace_installer.py` 第 730 行：stderr 裡要有 `https://code.claude.com/docs/en/setup`。
- 安裝程式 `governed-engineering-skills/scripts/install-marketplace.ps1` 第 303 行用 `Write-Error` 輸出錯誤訊息。
- Windows PowerShell 5.1 的 `Write-Error` 會照主控台寬度把訊息硬折行，並加上腳本路徑、`位於 … 字元`、`CategoryInfo` 等格式。網址因此被拆成 `https://code.claud` 與 `e.com/docs/en/setup` 兩行。
- 是否折到網址取決於路徑長度與主控台寬度，所以在某些機器上通過、在某些機器上失敗。
- 使用者實際看到的錯誤訊息也一樣被折斷，網址無法直接點開或複製。
- `Write-Error` 在 `scripts/*.ps1` 只出現這一處；沒有測試依賴它的格式。

2026-12-24 在新的 main（31080d0）上重新查證（暫存副本，已移除）：

- SPEC-0085 已完成並發佈，這個測試檔的既有 ruff／mypy 問題都已清掉。
- 問題還在：`Write-Error` 仍在第 303 行。換到較短的路徑時，舊測試在沒修的安裝程式上會通過，因為折行剛好沒切到網址。
- 新加的斷言在同一個路徑、沒修的安裝程式上會失敗；修好後通過，ruff 與 mypy 也沒有問題。
- 使用者平常雙擊 `Install Governed Engineering Skills.cmd` 啟動這個安裝程式，錯誤訊息直接顯示在視窗裡。

成功的樣子：安裝程式的錯誤訊息完整輸出、不被折行；這個測試在任何路徑長度下都通過。

## Solution

依序修改 `governed-engineering-skills` 套件：

1. 測試先行：在 `tests/flows/plugin-integration/distribution/test_cross_platform_marketplace_installer.py` 的 Windows 測試加斷言：失敗時整句錯誤訊息（含完整網址）在 stderr 中是同一行，且 stderr 沒有 PowerShell 錯誤格式（`CategoryInfo`、`FullyQualifiedErrorId`）；先確認失敗。
2. `scripts/install-marketplace.ps1` 第 303 行：`Write-Error $_.Exception.Message` 改為 `[Console]::Error.WriteLine($_.Exception.Message)`，結束碼維持 1。
3. 新增 `plugins/governed-engineering-skills/.changeset/` 的 patch 變更紀錄與 `release-intent.json`。
4. 把分支接到最新的 `origin/main`（分支還沒提交、沒推送過）：
   - 安裝程式與測試的修改可以直接套用。
   - `.github/validation/layout.yaml` 有衝突：保留 main 的登記，再加上本 SPEC 的登記；改到的測試檔沒有登記 sha256，不用重算。
   - 先放 SPEC-0085 的文件 commit（DEC-004），再放本 SPEC 的 commit。
5. 跑 CI workflow 的整套檢查，加上 `python .github/scripts/check_python.py`。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 安裝程式改用 `[Console]::Error.WriteLine(...)` 輸出錯誤訊息，結束碼維持 1；訊息不經 PowerShell 錯誤格式，不折行、不加腳本路徑前綴。加測試確認整句訊息不被折行。 |
| DEC-002 | 交付檢查發現的既有 Lint／Typecheck 問題，選擇「全部修好」後再交付（`delivery-quality-gate` 的既有警告問題）；格式化仍只處理改到的程式碼。 |
| DEC-003 | 「全部修好」另開 SPEC-0085 處理（先把 ruff 設定寫進建置，再修完全部問題）；本 SPEC 的交付等 SPEC-0085 完成。完成順序：SPEC-0085 → SPEC-0084 → SPEC-0083。 |
| DEC-004 | SPEC-0085 的驗收紀錄更新（只改 `specs/SPEC-0085-lint-typecheck-cleanup.md`）不單獨開 PR，用獨立的 commit 放進本 SPEC 的 PR 一起合併。 |

## Discussion

### Q-001: 要怎麼修？

- **Options:** (1) 安裝程式改用 `[Console]::Error.WriteLine(...)`，結束碼維持 1；改一行產品程式碼，加測試確認不折行；(2) 只改測試，比對前拿掉換行；使用者看到的網址仍被折斷；(3) 測試時把主控台寬度設很大；治標。
- **Answer:** 採用（選項 1）。
- **Result:** DEC-001

### Q-002: 改到的測試檔原本就有 5 個 Lint／Typecheck 問題，怎麼處理？

- **Background:** 開始執行後，`delivery-quality-gate` 對改到的 `test_cross_platform_marketplace_installer.py` 跑 ruff（行寬 100）與 mypy，發現 1 個 import 排序與 4 個 mypy 錯誤，`HEAD` 版本就有。
- **Options:** (1) 只把這個檔案整個清乾淨；(2) 全部修好：全專案的 Lint／Typecheck 問題一次修完；(3) 只確保新增的行沒問題，舊問題另開 SPEC（違反「不留基準線」規則）。
- **Answer:** 採用（選項 2：全部修好）。
- **Result:** DEC-002；超出本 SPEC 原範圍，狀態改回 working，範圍待討論。

### Q-003: 「全部修好」放在哪一份 SPEC？

- **Background:** 用 ruff（行寬 100）與 mypy 量全 monorepo 113 個 Python 檔：ruff 369 個問題（164 個可自動修），其中 governed-engineering-skills 294、.github 57、working-backwards 7、doc-coauthoring 6、discussion-picker-hook 5；mypy 169 個錯誤（governed-engineering-skills 31 個檔共 163、.github 6）。
- **Options:** (1) 新開 SPEC-0085 專門處理：先把 ruff 設定寫進建置，再修完全部問題；完成順序 SPEC-0085 → SPEC-0084 → SPEC-0083；成本：多一份 SPEC 與討論，但每個變更可以單獨審查、單獨還原；(2) 併進 SPEC-0084；成本：一行修正變成數百處修改，很難審查與還原；(3) 併進 SPEC-0083（它已有 ruff 設定的決定 DEC-009）；成本：測試範圍規則與全專案清理混在同一個變更。
- **Answer:** 採用（選項 1：新開 SPEC-0085）。
- **Result:** DEC-003

### Q-004: SPEC-0085 的驗收紀錄要單獨開 PR 嗎？

- **Background:** PR #102 合併後才能補上 CI 與發佈結果，所以 `main` 上的 SPEC-0085 仍是 `confirmed`；更新已提交在本機分支 `claude/spec-0085-evidence`。
- **Options:** (1) 放進本 SPEC 的 PR；成本：這個 PR 多一個無關的文件 commit；(2) 單獨開 PR；成本：使用者多合併一次。
- **Answer:** 「開始討論 SPEC-0084」（回覆「要照這個做法，現在開始討論 SPEC-0084 嗎？」，即選項 1）。
- **Result:** DEC-004

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | Windows 安裝程式失敗時，錯誤訊息完整輸出到 stderr，不被折行，結束碼為 1。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | `test_windows_installer_claude_target_uses_claude_plugin_commands` 通過，stderr 含完整的 `https://code.claude.com/docs/en/setup`。 | 開發機 | `py -3 -m unittest discover -s governed-engineering-skills/tests/flows/plugin-integration/distribution -p "test_*.py"` | PASS 2026-12-24：同一個路徑下，沒修的安裝程式失敗（stderr 找不到完整網址），修好後通過。 |
| AC-002 | REQ-001 | 同一測試斷言：整句錯誤訊息「Install Claude Code from https://code.claude.com/docs/en/setup, open a new terminal, then rerun this installer.」在 stderr 的同一行，且 stderr 不含 `CategoryInfo`、`FullyQualifiedErrorId`；與路徑長度、主控台寬度無關。 | 開發機 | 同上 | PASS 2026-12-24：修好後通過。code-review 用獨立的 PowerShell 片段試了 122 種連續的路徑長度，沒修的寫法在每一種長度都會被新斷言擋下；只看網址的舊斷言在其中 86 種會誤判通過。 |
| AC-003 | REQ-001 | CI workflow 的整套檢查通過（distribution、外掛、monorepo、架構閘門、發布排練、版本檢查、`check_python.py`）。 | 開發機 | distribution、monorepo、governance、diagnosis、plugin 測試，`assemble_plugin.py assemble`／`rehearse`、`validate_distribution.py`、`validate_integration.py`、`version_governance.py check`、兩個 Windows 安裝測試、`doc-coauthoring` 與 `working-backwards` 的 release check、`check_python.py`、`architecture_cli.py gate` | PASS 2026-12-24（main 31080d0 之上）：distribution 50 個（skipped=9）、monorepo 145 個（skipped=7）、governance 105／19／17、diagnosis 10 個都通過，其餘檢查全部通過；`Python checks PASSED: 5 parts`；閘門 `PASS: VERIFIED (phase=release, exit=0)`。只能在 Linux 跑的測試由 PR 的 CI 執行。 |

## Out of Scope

- 其他安裝程式（Linux shell、GUI 啟動器）的錯誤輸出。

## Revision History

- 2026-12-22: 建立 SPEC，記錄問題與原因，提出 Q-001。
- 2026-12-22: 記錄 Q-001（DEC-001），補上 Solution 與 AC-002、AC-003；討論完成。
- 2026-12-22: 使用者確認 SPEC，狀態改為 confirmed；尚未收到「開始執行」。
- 2026-12-22: 開始執行後的交付檢查發現既有 Lint／Typecheck 問題；記錄 Q-002（DEC-002）；狀態改回 working。
- 2026-12-22: 量出全專案 Lint／Typecheck 問題數量，提出 Q-003。
- 2026-12-22: 記錄 Q-003（DEC-003）：全部修好由 SPEC-0085 處理，本 SPEC 等待它完成後重新確認與「開始執行」。
- 2026-12-24: SPEC-0085 已發佈，重新開始；在新的 main 上查證問題與修正仍然成立，補上 Solution 第 4、5 步與 AC-003 的 `check_python.py`；記錄 Q-004（DEC-004）。等待使用者重新確認。
- 2026-12-24: 使用者確認 SPEC（含 DEC-004），狀態改為 confirmed，並說「開始執行」。
- 2026-12-24: 接到新的 main 並完成全部檢查，填寫 AC-001～AC-003 證據；code-review 兩個面向都沒有發現程式問題，依結果把變更紀錄改為「不再折行」、更正 Solution 第 4 步的 sha256 說明、直接列出 AC-003 的檢查項目。狀態改為 implemented。
