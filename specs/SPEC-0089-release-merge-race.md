---
spec_id: SPEC-0089
title: 兩個 Version PR 連續合併時，先合併的套件發佈失敗
status: implemented
---

# 兩個 Version PR 連續合併時，先合併的套件發佈失敗

## Problem

兩個套件的 Version PR 在很短時間內先後合併時，先合併的那個套件不會發佈。
它的 release 工作失敗，之後也沒有任何工作會補發，要人工觸發 workflow 才能補上。
成功的樣子：連續合併多個 Version PR，每個套件都自動發佈，不必人工補發。

### 發生經過（2026-12-23）

- 已確認：PR #93（working-backwards 0.2.3）合併，main 變成 `dcf0b4d`，觸發 run 51223225907。
- 已確認：幾秒後 PR #94（doc-coauthoring 0.3.2）合併，main 變成 `89a2886`。
- 已確認：run 51223225907 的 release 工作在「Propose the working-backwards package version」步驟失敗：
  `ERROR: stale workflow cannot replace a Version PR from an older main source`。
- 已確認：`89a2886` 觸發的 working-backwards run 51223260642 裡，scope 判斷 working-backwards 沒有變動，release 被跳過。
- 已確認：結果是 `working-backwards@0.2.3` 沒有 tag，也沒有發佈；doc-coauthoring 0.3.2 正常發佈。
- 已確認：在 main 上手動觸發 workflow（run 51224039600）後，version 回報 `"changed": "false"`，publish 回報 `"published"`，tag 建在 `89a2886`。

### 程式事實

- 已確認：`.github/scripts/package_release.py` 的 `update_version_pr` 第一步就比對「這次 run 的 commit」和「目前的 main」，不同就丟出上面的錯誤。
  這個檢查在「確認有沒有待發的 changeset」之前，所以即使已經沒有東西要開 Version PR、只需要發佈，也會失敗。
- 已確認：三個 workflow 的 release 工作都是先跑 `version`，`changed == 'false'` 才跑 `publish`：
  `.github/workflows/working-backwards.yml`、`.github/workflows/doc-coauthoring.yml`、`.github/workflows/release.yml`（governed-engineering-skills）。三個套件都會遇到這個問題。
- 已確認：這個檢查是 SPEC-0064 加的，用來防止舊的 run 覆蓋較新的 Version PR 分支（SPEC-0064 AC-008）。
  測試：`test_package_release.py` 的 `test_old_workflow_cannot_replace_a_newer_version_pr_branch`。
- 已確認：`publish_package` 另有自己的保護：版本不能比已發佈的舊（`stale workflow cannot downgrade`），同版本內容不同會被拒絕。
- 已確認：手動觸發時，`detect` 沒有 base，會選所有套件，release 一定會跑；按「Re-run jobs」則仍用舊 commit，會再失敗一次。

### 模擬結果（2026-12-23）

- 方法：拋棄式腳本 `scratchpad/sim0089/simulate_race.py`，用真正的 `package_release.py` 函式、真的 Git 遠端，只把 `gh` 換成假的；套件的 check/apply 沿用 `test_package_release.py` 的假套件寫法。
- 已確認，情境 A（連續合併兩個 Version PR，今天的事故）：
  - 現在的程式：wb 發佈失敗（同樣的 stale 錯誤），doc 發佈 0.3.2。
  - 加上 DEC-003 後，不論 Q-003 選哪個：wb 發佈 0.2.3，doc 發佈 0.3.2。
- 已確認，情境 B（連續合併兩個不同套件的功能 PR）：
  - 現在的程式、Q-003 選 2：wb 失敗，遠端沒有 wb 的 Version PR 分支；只有 doc 的。
  - Q-003 選 3：wb 略過、沒有錯誤紀錄，遠端一樣沒有 wb 的 Version PR 分支。
  - Q-003 選 1：兩個 Version PR 分支都有，各自只改到自己的套件檔案。
- 已確認，情境 C（同一套件連續合併兩個功能 PR，兩次 run 都選到 wb）：
  - 現在的程式：第一次失敗、第二次開出 Version PR（0.3.0，含兩個變更）。
  - Q-003 選 1：兩次都推送，結果仍是 0.3.0、含兩個變更，沒有重複升版。

## Solution

修改 `.github/scripts/package_release.py` 的 `update_version_pr`：

1. 先在這次 run 的 commit 上跑 check 與 apply，看版本號有沒有變。
2. 沒有變（沒有待發的 changeset）：回報「沒有變動」，不檢查 main 是否已更新；workflow 接著用這次 run 的 commit 發佈（DEC-003）。
3. 有變、而且 main 已更新：丟掉這次試算的結果，切到最新的 main，重新 check 與 apply，再開或更新 Version PR（DEC-004）。
   - 丟掉試算結果時，只還原套件根目錄與版本檔的已追蹤檔案（`--no-overlay`），只刪除試算新產生的未追蹤檔；試算前就存在的未追蹤檔一律保留（repo 規定：保留使用者的未追蹤資料）。
4. 切到最新 main 後已經沒有待發的 changeset：略過，輸出 `changed=skipped`，日誌寫明「這些變更已在較新的 main 版本化，由較新的 run 發佈」（DEC-006）。
5. 有變、main 沒更新：照現在的流程開或更新 Version PR。
6. 測試照 tdd 先紅後綠，寫在 `test_package_release.py` 的 `MergeRaceTests`。既有的 `test_old_workflow_cannot_replace_a_newer_version_pr_branch` 改成測「舊 run 沒有待發的 changeset 時只回報沒有變動、不動到較新的 Version PR 分支」；「舊 run 改用最新 main、不用舊內容蓋掉較新的 Version PR」由新測試涵蓋。
7. 更新 `.github/validation/layout.yaml` 的雜湊，登記 SPEC-0089；不加 changeset（DEC-005）。
8. 推送前比對：新 commit 的 tree 和遠端 Version PR 分支 head 的 tree 相同時，不推送，日誌寫明「Version PR 已是最新」，其餘照常（DEC-007）。
9. 試算前檢查套件根目錄與版本檔有沒有未 commit 的修改，有就報錯停止、不動任何檔案（DEC-008）。
10. `detect` 加選項（例如 `--include-unreleased`）：版本號還沒有 tag 的套件一律選進來；三個 workflow 的 scope 只在 push 事件傳這個選項（DEC-010）。
11. 第二次 code review 的修正：測試改用 `assertIs` 區分 `True` 與 `skipped`；假的版本工具支援多個 changeset，讓 AC-003 真的測到兩個 changeset 只升一次版；AC-005 補上「試算產生的檔案已刪除」的檢查；合併重複的未追蹤檔查詢與重複的 `if previous`。
12. code review 的小修正一起做：變數改名、註解寫實（依賴 workflow 的 concurrency 依序執行）、錯誤訊息符合實際情況。

## Out of Scope

已知剩餘風險（DEC-010、DEC-011，接受不修）：
- 被取消的是功能 PR 合併時，Version PR 要等該套件下次變動或手動觸發才開出來。
- 被取消的是某套件 Version PR 的合併、而下一次推送又帶來同一套件的新 changeset 時，那個版本（例如 0.2.3）不會有 tag 與發佈紀錄，內容跟著下一個版本一起發佈；在下一個 Version PR 合併前，每次推送都會重跑該套件的驗證。
- 新登記、還沒有任何 tag 的套件，每次推送都會被選進來，直到第一次發佈成功；發佈一直失敗時，每次推送 main 都是紅的。

- 不重新討論「防止舊 run 覆蓋較新 Version PR」這個保護該不該存在（SPEC-0064 AC-008）。
- 不改 GitHub Actions 的 Node.js 20 棄用警告。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 用 ask-matt 討論這個 SPEC。 |
| DEC-002 | （已被 DEC-003 取代）不改發佈程式。只寫規定：一次只合併一個 Version PR，等它的 release 工作跑完再合併下一個；發佈失敗時在 main 上手動觸發該套件的 workflow 補發（不要按 Re-run jobs）。 |
| DEC-003 | 改發佈程式，取代 DEC-002：`update_version_pr` 只有在真的要開或更新 Version PR 時才檢查 main 是否已更新；沒有待發的 changeset 時回報「沒有變動」，接著用這次 run 自己的 commit 發佈。三個套件共用這段程式，一起生效。 |
| DEC-004 | main 已更新、而且這次 run 還有待發的 changeset 時，切到最新的 main 再開或更新 Version PR，不再直接失敗。Version PR 仍要審核並跑自己的 CI 才會發佈。 |
| DEC-006 | 切到最新 main 重算後已經沒有待發的 changeset（已被較新的 Version PR 版本化）時，略過：不開 Version PR、不發佈，version 步驟輸出 `changed=skipped` 並在日誌寫明原因，CI 顯示成功。workflow 只在 `changed == 'false'` 時發佈，不用改 workflow。 |
| DEC-007 | 重建出的 Version PR 內容（tree）和遠端 Version PR 分支相同時，不推送，日誌寫明「Version PR 已是最新」；仍照常確認 PR 存在（沒有就開），version 步驟回報有變動，workflow 不發佈。 |
| DEC-008 | version 步驟在試算前先檢查套件根目錄與版本檔有沒有未 commit 的修改（含已追蹤檔的修改與 index 變更）；有就報錯停止，不動任何檔案。 |
| DEC-009 | 三次以上連續合併時 concurrency 取消排隊 run 造成的漏發，也在這個 SPEC 處理；做法見 DEC-010。 |
| DEC-010 | 推送到 main 時，scope 除了看這次推送改了什麼，也把「目前版本號還沒有 `<套件>@<版本>` tag」的套件選進來，讓已合併但沒發佈的 Version PR 由下一個 run 補發。只在 push 事件加這個判斷（PR 不加；手動觸發本來就選全部）。被取消的若是功能 PR 合併，Version PR 等該套件下次變動或手動觸發才開出來（已接受的剩餘風險）。 |
| DEC-011 | 接受 Q-009 的兩種情況，記為已知剩餘風險（見 Out of Scope），不再修改。 |
| DEC-005 | 只改 repo 根目錄的 `.github/`，不加任何套件的 changeset（前例：加入這個檢查的 commit `8048e7a` 也沒有 changeset）；更新 `.github/validation/layout.yaml` 的雜湊。 |

## Discussion

### Q-000: 這個 SPEC 用哪個 skill 討論？

- **Options:** (1) ask-matt，直接討論怎麼修，代價是不回頭討論檢查本身該不該存在；(2) working-backwards，代價是步驟比問題多；(3) doc-coauthoring，代價是不適合修程式
- **Answer:** ask-matt（採用）
- **Result:** DEC-001

### Q-001: 要怎麼修？

- **Options:** (1) 只有真的要開 Version PR 時才檢查 main 是否已更新，代價是改程式與補測試；(2) 發現 main 已更新時改用最新 main，代價是發佈未驗證內容；(3) 不改程式只寫規定，代價是靠人記得；(4) 每次 main 更新所有套件都跑 release，代價是 CI 時間增加且時間差仍在
- **補充說明：** 使用者問「都是 git pull 下來安裝，為什麼會有這個問題」。查證：`install.py` 旁邊有 `package.json` 時直接安裝本機內容，不讀發佈分支；只有 `--version` 下載與從 `marketplace-release` 安裝的 mattpocock-skills 外掛會受影響。
- **Answer:** 只寫規定
- **Result:** DEC-002

### Q-002: 規定寫在哪裡？（撤回）

- **Options:** (1) README 加規定、CLAUDE.md 加一行；(2) 只寫 README；(3) 寫在 `.github/RELEASE-APP.md`
- **使用者回應：** 「這些都 git 自行處理就好了，為什麼要幫把規定？」「既然是 GitHub Action 處理，為什麼要開這個 SPEC 修改？」說明：GitHub Actions 只負責執行，發佈邏輯是 repo 裡的 `package_release.py`；要自動處理就得改它。
- **Revised answer to Q-001:** 改發佈程式
- **Result:** DEC-003（取代 DEC-002），Q-002 撤回

### Q-003: main 已更新、而且還有待發的 changeset 時，要怎麼做？

- **Options:** (1) 改用最新的 main 開或更新 Version PR，代價是多一段切換邏輯與測試；(2) 維持直接失敗，代價是 Version PR 可能沒開出來；(3) 不報錯直接略過，代價是沒開出來也沒紀錄
- **使用者回應：** 「你先模擬確認哪個對使用者比較好」→ 模擬結果見 Problem「模擬結果」。
- **Answer:** 選 1
- **Result:** DEC-004

### Q-004: 舊 run 有待發的 changeset，但最新 main 上已經被另一個 Version PR 版本化了，要怎麼做？

- **來源：** 開始執行後的 code review（Spec 軸）。
- **Options:** (1) 略過、不發佈、CI 成功並在日誌寫明原因；(2) 維持失敗但改正錯誤訊息；(3) 維持現狀
- **Answer:** 採用 1
- **Result:** DEC-006

### Q-005: 晚到的舊 run 重建出和遠端 Version PR 一模一樣的內容時，要不要照樣推送？

- **來源：** 開始執行後的 code review（Spec 軸）。
- **Options:** (1) 內容相同就不推送，只回報 Version PR 已是最新；(2) 照樣推送；(3) 內容相同時報錯
- **Answer:** 採用 1
- **Result:** DEC-007

### Q-006: 本機執行時，套件資料夾裡有還沒 commit 的修改，要怎麼辦？

- **來源：** 第二次 code review（Standards 軸）。
- **Options:** (1) 試算前先檢查，有未 commit 的修改就報錯停止、不動任何檔案；(2) 只在要切換時才檢查；(3) 不處理，只在註解寫明只給 CI 用
- **Answer:** 採用 1
- **Result:** DEC-008

### Q-007: 三次以上的合併緊接著發生時仍可能漏發，要在這個 SPEC 處理嗎？

- **來源：** 第二次 code review（Spec 軸，剩餘風險）。
- **Options:** (1) 另開 SPEC；(2) 在這個 SPEC 一起處理；(3) 不處理，偶爾手動補發
- **Answer:** 採用 2（在這個 SPEC 一起處理）
- **Result:** DEC-009

### Q-008: 要用什麼方式補上被取消的 run？

- **Options:** (1) 推送到 main 時，版本號還沒有 tag 的套件也選進來；(2) 沒有 tag 或有待發 changeset 的都選進來；(3) 另加定時 workflow
- **補充事實：** 目前三個套件的版本都有 tag（governed-engineering-skills 0.29.0、doc-coauthoring 0.4.0、working-backwards 0.3.0），改上線後不會立刻觸發額外發佈。
- **Answer:** 採用 1
- **Result:** DEC-010

### Q-009: DEC-010 沒涵蓋到的兩種情況，要接受並記錄，還是再修？

- **來源：** 第三次 code review（Spec 軸）。
- **Options:** (1) 接受，寫進已知剩餘風險；(2) 修情況 A：先發佈沒有 tag 的版本；(3) 兩種都修，同一次 run 先發佈再開 Version PR
- **Answer:** 採用 1
- **Result:** DEC-011

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | 這次 run 的 commit 沒有待發的 changeset 時，version 步驟回報「沒有變動」，即使 main 已更新也不失敗，讓 workflow 接著發佈。 |
| REQ-002 | main 已更新、而且這次 run 有待發的 changeset 時，從最新的 main 開或更新該套件的 Version PR，Version PR 只改到該套件的檔案。 |
| REQ-003 | 原有的保護不變：Version PR 不會用比最新 main 舊的內容產生；同一套件連續觸發不會重複升版；`publish_package` 的降版與同版不同內容保護不變。 |
| REQ-004 | 不破壞現有功能：monorepo 全部測試、架構閘門都通過；改到的檔案 Lint 與型別問題不比修改前多。 |
| REQ-005 | 切到最新 main 後已經沒有待發的 changeset 時，version 步驟略過（`changed=skipped`）、不發佈、不失敗，日誌寫明原因；丟掉試算結果時不刪除試算前就存在的未追蹤檔。 |
| REQ-006 | 重建出的 Version PR 內容和遠端 Version PR 分支相同時，不推送新 commit，遠端分支 head 不變。 |
| REQ-007 | 套件根目錄或版本檔有未 commit 的修改時，version 步驟報錯停止，不改動任何檔案。 |
| REQ-008 | 推送到 main 時，版本號還沒有 tag 的套件會被選進 scope，即使這次推送沒改到它；版本號已有 tag、這次也沒改到的套件不選。PR 事件不受影響。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | 套件 A 的 Version PR 合併在 m1，main 再前進到 m2；在 m1 跑 version 步驟回傳「沒有變動」，不丟出 stale 錯誤。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試（真 Git 遠端、假 `gh`） | PASS 2026-12-23：`test_merged_version_pr_still_publishes_after_main_moves_on` 在 origin/main 的 `package_release.py` 上紅（`stale workflow cannot replace a Version PR`），修改後綠；改寫的 `test_old_workflow_cannot_replace_a_newer_version_pr_branch` 綠（回傳 False、較新的 Version PR 分支不變）。 |
| AC-002 | REQ-002 | 套件 A 的 changeset 在 m1，套件 B 的 changeset 在 m2；在 m1 跑套件 A 的 version 步驟，遠端出現 A 的 Version PR 分支，以 m2 為基礎，只改到 A 的檔案。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試 | PASS 2026-12-23：`test_version_pr_opens_from_newer_main_when_another_package_merged_first` 修改前紅（stale 錯誤）、修改後綠：Version PR 的父 commit 是 m2，只改到 `wb/` 的檔案，版本 0.3.0。 |
| AC-003 | REQ-003 | 同一套件連續兩個 changeset 觸發兩次 run，Version PR 版本只升一次，且包含兩個變更；舊 run 不會用舊內容蓋掉較新的 Version PR 分支。 | 開發機 | `test_package_release.py` 新增測試，並改寫 `test_old_workflow_cannot_replace_a_newer_version_pr_branch` | PASS 2026-12-23：`test_same_package_merged_twice_bumps_once_with_both_changes`（minor 與 patch 兩個 changeset → 只升到 0.3.0，CHANGELOG 列出兩個，兩個 intent 都已消耗）與 `test_late_old_run_does_not_replace_a_newer_version_pr_with_older_content` 修改前紅、修改後綠。 |
| AC-004 | REQ-004 | monorepo 全部測試、架構 release gate 都通過；改到的兩個 Python 檔，ruff 與 mypy 的問題數不比修改前多（`check_python.py` 要等 SPEC-0085 合併才有，這裡用 SPEC-0085 的設定直接跑）。 | 開發機 | `py -3 -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py"`、architecture gate、`ruff check`／`mypy --config-file <SPEC-0085 pyproject.toml>` 修改前後比較 | PASS 2026-12-23：monorepo 132 個測試 OK（skipped=7）；architecture release gate `PASS: VERIFIED`；ruff／mypy（SPEC-0085 設定）：`package_release.py` 修改前後都 0 項，測試檔 ruff 6→5、mypy 3→3（既有問題，留給 SPEC-0085）；只排版改到的範圍。過程中 `test_doc_release` 與 `test_old_workflow_cannot_downgrade...` 各偶發失敗一次（WinError 5／git 128），單獨重跑與全套重跑都通過，與本修改無關。 |
| AC-005 | REQ-005 | 舊 run 有待發的 changeset、最新 main 已版本化：version 步驟輸出 `changed=skipped`、不推送任何分支、不丟錯；套件資料夾裡試算前就有的未追蹤檔仍在。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試（含 `main()` 輸出） | PASS 2026-12-23：`test_old_run_skips_when_newer_main_already_versioned_its_changes` 修改前紅（`main()` 回傳 1）、修改後綠：`changed=skipped`、日誌寫明原因、不推送、試算前的未追蹤檔仍在、試算產生的 CHANGELOG 已刪；把刪檔那行改掉的突變會讓它變紅。`test_rebuild_keeps_an_uncommitted_local_changeset` 修改前紅（本機 changeset 遺失）、修改後綠。 |
| AC-006 | REQ-006 | 較新的 run 已推出 Version PR 後，晚到的舊 run 重建出相同內容：遠端 Version PR 分支 head 的 commit 不變，version 步驟回報有變動、不丟錯。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試 `test_late_old_run_...` | PASS 2026-12-23：`test_late_old_run_does_not_replace_a_newer_version_pr_with_older_content` 修改前紅（推出新 commit）、修改後綠：遠端 Version PR 分支 head 不變，回傳 `True`（`assertIs`）。 |
| AC-007 | REQ-007 | 套件資料夾裡已追蹤檔有未 commit 的修改時，version 步驟報錯；修改內容、遠端分支都不變。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試 | PASS 2026-12-23：`test_uncommitted_package_changes_stop_the_version_step_untouched` 修改前紅（沒有報錯）、修改後綠；`test_staged_package_changes_also_stop_the_version_step` 綠（index 變更也會停止）。 |
| AC-008 | REQ-008 | 用真的 Git repo：套件 A 版本已有 tag、套件 B 版本沒有 tag，這次推送只改到其他檔案；帶選項的 `detect` 選出 B、不選 A；不帶選項時兩個都不選。三個 workflow 的 scope 步驟只在 push 事件傳這個選項。修改前紅、修改後綠。 | 開發機 | `test_package_release.py` 新增測試（detect 與 workflow 內容檢查） | PASS 2026-12-23：`test_push_scope_also_selects_a_package_whose_version_has_no_tag` 修改前紅（不認得 `--include-unreleased`）、修改後綠（帶選項選出 doc、不選 wb；不帶選項兩個都不選）；`test_workflows_include_unreleased_packages_only_on_push` 修改前三個 workflow 都紅、修改後綠。 |

## Revision History

- 2026-12-23: 建立 SPEC，記錄 run 51223225907 的失敗經過、程式事實與手動補發結果；記錄 Q-000 的回答，提出 Q-001。
- 2026-12-23: 記錄 Q-001 的回答「只寫規定」（DEC-002），提出 Q-002。
- 2026-12-23: 使用者把 Q-001 改答「改發佈程式」（DEC-003 取代 DEC-002），撤回 Q-002，提出 Q-003。
- 2026-12-23: 使用者要求先模擬；記錄情境 A、B、C 的模擬結果，Q-003 維持待答。
- 2026-12-23: 記錄 Q-003 的回答「選 1」（DEC-004）與 changeset 處理（DEC-005），補上 Solution、Requirements、Acceptance Criteria；討論完成，等使用者確認。
- 2026-12-23: 使用者確認 SPEC，狀態改為 confirmed；尚未「開始執行」。
- 2026-12-23: 開始執行後的 code review 發現 SPEC 沒規定的情況（Q-004）、AC-004 引用尚未合併的 `check_python.py`、Solution 5 的期望寫法不符；狀態改回 working，需重新確認與「開始執行」。
- 2026-12-23: 記錄 Q-004 的回答「採用 1」（DEC-006、REQ-005、AC-005）；修正 Solution、AC-004；提出 Q-005。
- 2026-12-23: 記錄 Q-005 的回答「採用 1」（DEC-007、REQ-006、AC-006）；討論完成，等使用者重新確認。
- 2026-12-23: 使用者確認修訂版 SPEC，狀態改為 confirmed；需要新的「開始執行」。
- 2026-12-23: 第二次 code review：發現本機未 commit 修改會被還原（Q-006）；AC-006 方法欄「改寫」更正為「新增」；狀態改回 working，需重新確認與「開始執行」。
- 2026-12-23: 記錄 Q-006 的回答「採用 1」（DEC-008、REQ-007、AC-007）；提出 Q-007。
- 2026-12-23: 記錄 Q-007 的回答「在這個 SPEC 一起處理」（DEC-009），提出 Q-008。
- 2026-12-23: 記錄 Q-008 的回答「採用 1」（DEC-010、REQ-008、AC-008），補上第二次 code review 的修正項目；討論完成，等使用者重新確認。
- 2026-12-23: 使用者確認第三版 SPEC，狀態改為 confirmed；需要新的「開始執行」。
- 2026-12-23: 第三次 code review：修正本機未 commit 的 changeset 在丟掉試算結果時被刪（REQ-005，先保存再還原）、補 index 變更測試（AC-007）、測試行長；發現 DEC-010 沒涵蓋的兩種情況（Q-009），狀態改回 working，需重新確認與「開始執行」。
- 2026-12-23: 記錄 Q-009 的回答「接受」（DEC-011），把剩餘風險寫進 Out of Scope；討論完成，等使用者重新確認。
- 2026-12-23: 使用者確認第四版 SPEC，狀態改為 confirmed；需要新的「開始執行」。
- 2026-12-23: 開始執行後完成實作，記錄 AC-001 到 AC-008 的證據，狀態改為 implemented。
