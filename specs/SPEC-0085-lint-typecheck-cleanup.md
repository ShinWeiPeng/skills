---
spec_id: SPEC-0085
title: 全專案 Lint／Typecheck 問題清零
status: implemented
---

# 全專案 Lint／Typecheck 問題清零

## Problem

SPEC-0084 交付檢查時，`delivery-quality-gate` 發現改到的檔案原本就有 Lint／Typecheck 問題。使用者選擇「全部修好」再交付（SPEC-0084 DEC-002），並決定另開本 SPEC 處理（SPEC-0084 DEC-003）。

事實（2026-12-22 於 `origin/main` 29d2671 量測）：

- 專案沒有任何 ruff、mypy 或格式化設定檔，CI workflow 也不跑 Lint／Typecheck。
- 使用者已在 SPEC-0083 DEC-009 選定 ruff、行寬 100、其餘用 ruff 預設規則。
- 以 `ruff check --isolated --line-length 100` 量全 monorepo 113 個追蹤中的 Python 檔：369 個問題，164 個可自動修。

| 部分 | ruff 問題 | mypy 錯誤 |
|---|---|---|
| `governed-engineering-skills` | 294 | 163（31 個檔，逐檔檢查） |
| `.github` | 57 | 6 |
| `working-backwards` | 7 | 0 |
| `doc-coauthoring` | 6 | 0 |
| `discussion-picker-hook` | 5 | 0 |

- 一次對全部檔案跑 mypy 會因 `doc-coauthoring/scripts/install.py` 與 `discussion-picker-hook/scripts/install.py` 模組同名而停止。
- 每個套件有自己的 changeset、版本與發布流程（根目錄 `CLAUDE.md`）。
- 上表的 mypy 數字是第一次量法；改以 mypy 2.5.0 逐檔、`--follow-imports=silent` 量全部 113 個檔，預設規則是 226 個錯誤（見 Q-006）。交付以 `check_python.py` 的實際結果為準。

成功的樣子：範圍內的 Python 程式碼 `ruff check` 與 `mypy` 都是零問題，設定寫在建置中，之後的交付都能用同一組指令檢查。

完成順序：本 SPEC → SPEC-0084 → SPEC-0083。

### 接到新的 main（2026-12-23 量測）

本分支的 commit `4c8551d` 以 29d2671 為基礎。之後 main 前進到 b3b7081（SPEC-0086、0087、0089、0090 已合併並發版）。在暫存副本試接，結果如下：

- 衝突共 9 個檔案：`layout.yaml` 和 8 個 Python 檔（`doc-coauthoring`、`working-backwards` 的 `install.py`、`release.py`，以及它們的 4 個測試檔）。
- 這 8 個 Python 檔已在 SPEC-0086、0087、0090 照本 SPEC 的設定清乾淨，直接採用 main 的版本就是零問題。
- 採用後用 `check_python.py` 檢查全部檔案，只剩 2 個 ruff 問題，沒有 mypy 錯誤。兩個都是 `test_package_release.py` 的 `sys` 未定義：本 SPEC 拿掉了當時沒用到的 `import sys`，SPEC-0089 的新測試又用到它。保留 `import sys` 即可。
- `discussion-picker-hook/scripts/install.py` 還有 1 處排版不符。SPEC-0087 已決定由本 SPEC 處理。
- 忽略註解由 36 條變成 34 條：
  - 少 5 條 `TRY004`：`doc-coauthoring/scripts/release.py` 1 條、`working-backwards/scripts/install.py` 3 條、`working-backwards/scripts/release.py` 1 條。
  - 多 3 條 `UP036`（SPEC-0087 加的）：三個 `install.py` 的第 11 行，原因寫在上一行。
- 各套件剩下的程式改動：`governed-engineering-skills` 照舊；`doc-coauthoring` 只剩 `validate_hackmd_note.py`；`working-backwards` 一行都不剩。
- 拿掉 changeset 後跑 release check：`working-backwards` 通過，`doc-coauthoring` 失敗（有改動就必須附 changeset）。
- SPEC-0087 已把套件承諾改為 Python 3.11 以上，DEC-009 提到的不一致已經解決。

## Solution

1. 新增 repo 根目錄 `pyproject.toml`，只放工具設定：
   - ruff：`line-length = 100`、`target-version = "py311"`，規則用 ruff 預設，不關任何規則。
     - ruff 預設規則不含行寬檢查（E501），所以 `line-length = 100` 只用在格式化，`check_python.py` 不會擋下超過 100 字元的行（code-review 補記）。
   - mypy：預設規則、`python_version = "3.11"`。
   - mypy 另有兩項設定（交付時補記，見 Revision History）：
     - `platform = "linux"`：CI 在 Linux 跑，本機用同一平台檢查才會得到相同結果。
     - `mypy_path`：列出腳本與測試在執行時才加進 `sys.path` 的三個資料夾，讓 mypy 找得到這些模組。
   - 不在設定檔裡讓任何模組免查（DEC-008）；`clang`、`gi` 沒有型別資訊套件可裝，改在 import 那一行加忽略註解。
2. 新增 `.github/requirements-lint.txt`，固定 ruff 與 mypy 版本（本機量測用的 ruff 0.17.8、mypy 2.5.0）。
   - 另固定 `types-PyYAML`、`types-pyserial` 兩個型別資訊套件（交付時補記）：少了它們，mypy 會對 `yaml`、`serial` 報 34 個「找不到型別」錯誤。
   - 另固定 `PyYAML`（DEC-010）：CI 先跑 `test_check_python.py` 時，要用它解析 `lint.yml`。
3. 新增 `.github/scripts/check_python.py`：
   - 對 git 追蹤中的 Python 檔，依五個部分（`governed-engineering-skills`、`.github`、`working-backwards`、`doc-coauthoring`、`discussion-picker-hook`）分別跑 `ruff check` 與 `mypy`，避開同名 `install.py` 讓 mypy 停止的問題。
   - mypy 實際是每個資料夾各跑一次、各用一份快取：`governed-engineering-skills` 內有三份同名的架構工具副本，同一部分一起跑會互相沿用結果（code-review 補記）。
   - 任何一個部分有問題就以非零結束碼結束，並印出是哪個部分、哪個檔案。
   - 工具快取放在 repo 之外或已被忽略的位置，不在測試資料夾留下 `.ruff_cache`、`.mypy_cache`（這兩個會讓架構閘門 BLOCKED）。
4. 新增 `.github/workflows/lint.yml`：每個 PR 與 main 的 push 都跑；ubuntu-latest、Python 3.13；安裝 `requirements-lint.txt` 後執行 `python .github/scripts/check_python.py`；失敗就擋下 PR。
   - 另有三項（DEC-010）：正式檢查前先跑 `test_check_python.py`，確認檢查腳本本身沒壞；`workflow_dispatch` 可在 GitHub 網頁手動執行；`concurrency` 加 `cancel-in-progress`，同一分支推了新版本時取消舊的檢查。
   - 要真正擋下 PR，還要在 GitHub 分支保護把這個 job 設為必要檢查；那是 GitHub 網站上的設定，不在本次改動內，開 PR 後請使用者設定（code-review 補記）。
5. 修好全部 Python 檔的 ruff 與 mypy 問題，不改變程式的行為。
   - 只有確實修不了的地方才加 `# noqa: <規則>` 或 `# type: ignore[<代碼>]`，同一行寫原因（3 條 `UP036` 例外，寫在上一行，見 REQ-001），並列在下方「忽略註解清單」。
   - 只修檢查報出的問題，不順便重新排版其他程式碼；`discussion-picker-hook/scripts/install.py` 例外，見第 10 步。
6. 根目錄 `README.md` 加一節「Python Lint／Typecheck」，說明如何安裝版本固定的工具並執行 `check_python.py`。
7. 新檔案登記到 `.github/validation/layout.yaml`，讓架構閘門維持 VERIFIED。
8. `governed-engineering-skills`、`doc-coauthoring`、`working-backwards` 各加一筆 patch changeset。
9. 全部改動放在一個分支、一個 commit、一個 PR（DEC-007）。
10. 接到新的 main（分支還沒推送過，直接把這一個 commit 移到最新的 `origin/main` 上）：
   - 8 個衝突的 Python 檔採用 main 的版本。
   - `layout.yaml` 保留兩邊的 SPEC 登記，測試檔的 sha256 依合併後的內容重算。
   - `test_package_release.py` 保留 `import sys`。
   - `discussion-picker-hook/scripts/install.py` 整檔用 `ruff format` 整理。
   - 重跑全部驗收檢查，用新結果取代舊證據。

忽略註解清單（接到新的 main 後共 34 條；除了 `UP036` 的原因寫在上一行，其餘都寫在同一行）：

- `# noqa: TRY004 - invalid file content; callers catch ValueError`（14 條）：讀到的檔案內容型別不對時刻意丟 `ValueError`，因為呼叫端只接 `ValueError`；改丟 `TypeError` 會改變程式行為。
  - `discussion-picker-hook/scripts/install.py`：84、87、90
  - `governed-engineering-skills/plugins/governed-engineering-skills/scripts/version_governance.py`：282、351、357
  - `render_architecture.py` 三份副本（`skills/.../scripts/`、`skills/.../tools/architecture/`、`tools/architecture/`）：98
  - `validation_layout.py`：`skills/.../scripts/` 99；`skills/.../tools/architecture/` 100、630；`tools/architecture/` 100、631
- `# noqa: UP036`（3 條，SPEC-0087 加入）：給舊版 Python 看的版本檢查，ruff 以 3.11 為目標時會當成多餘。`discussion-picker-hook`、`doc-coauthoring`、`working-backwards` 的 `scripts/install.py`：11。
- `# noqa: BLE001`（5 條）：刻意接住所有例外。
  - `ast_analyzer.py` 三份副本：1205，`libclang raises binding-specific exceptions`
  - `governed-engineering-skills/scripts/validate_distribution.py`：271，`report all bounded assembly failures together`
  - `governed-engineering-skills/tests/modules/governance_workflow_domain/support/fanout_reference.py`：25，`subscriber boundaries intentionally isolate failures`
- `# type: ignore[attr-defined]  # missing in this mirror`（2 條）：`governed-engineering-skills/tools/architecture/architecture_cli.py` 與 `skills/.../tools/architecture/architecture_cli.py` 的 305 行。這兩份副本的 `bootstrap_project.py` 沒有 `synchronize_tools`，`sync-tools` 指令會失敗；這是原本就有的缺陷，本 SPEC 不改行為，上一行註解有說明，另案處理。
- `# type: ignore[import-not-found, import-untyped]  # libclang bindings ship no type stubs`（9 條，DEC-008）：`clang` 沒有型別資訊；本機有裝時 mypy 報 `import-untyped`，CI 沒裝時報 `import-not-found`，所以兩個代碼都要寫。
  - `ast_analyzer.py` 三份副本：1118
  - `libclang_toolchain_adapter.py` 三份副本：344、420
- `# type: ignore[import-not-found]  # PyGObject ships no type stubs`（1 條，DEC-008）：`.github/tests/flows/plugin-integration/monorepo/desktop_runtime.py`：285。

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 範圍是整個 monorepo 五個部分（`governed-engineering-skills`、`.github`、`working-backwards`、`doc-coauthoring`、`discussion-picker-hook`）。ruff 與 mypy 設定放在 repo 根目錄的 `pyproject.toml`，所有部分共用。有獨立發版的三個套件（`governed-engineering-skills`、`doc-coauthoring`、`working-backwards`，見 `release-packages.json`）各加一筆 changeset；`.github` 與 `discussion-picker-hook` 沒有獨立發版。 |
| DEC-002 | 範圍內追蹤中的 Python 檔全部要修：38 個測試檔（85 個 ruff 問題、30 個 mypy 錯誤）和 75 個技能內附腳本與工具（284 個 ruff 問題、139 個 mypy 錯誤）。 |
| DEC-003 | 每個問題都真的修好，不在 `pyproject.toml` 關掉任何 ruff 預設規則。只有確實修不了的地方（例如平台差異）才用 `# noqa: <規則>` 或 `# type: ignore[<代碼>]`，同一行寫明原因，並逐條列在本 SPEC 的 Solution。不留基準線。 |
| DEC-004 | CI 加一個 Lint／Typecheck job，只在 ubuntu、Python 3.13 跑一次，有問題就擋下 PR；ruff 與 mypy 的版本固定。 |
| DEC-005 | 新增 `.github/scripts/check_python.py`，分部分跑 ruff 與 mypy，本機與 CI 都只呼叫它；ruff 與 mypy 版本固定在 `.github/requirements-lint.txt`；新增 `.github/workflows/lint.yml`，每個 PR 與 main 的 push 都跑，不看改到哪個套件；README 加一節說明怎麼跑。腳本登記到 `.github/validation/layout.yaml`，並有自己的測試。 |
| DEC-006 | mypy 用預設規則，`python_version = "3.11"`；ruff `target-version = "py311"`，都以 CI 支援的最低版本檢查。 |
| DEC-007 | 全部改動放在一個分支、一個 commit、一個 PR。使用者接受審查時分不出修正屬於哪個部分、出問題只能整個撤銷。 |
| DEC-008 | 保留 `platform = "linux"`、`mypy_path` 與三個固定版本的型別相關套件；不用設定檔讓 `clang`、`gi` 免查，改在 10 行 import 各加寫明原因的 `# type: ignore`，列進忽略註解清單。之後新增這兩個模組的 import 也要各自加註解。 |
| DEC-009 | 維持 DEC-006 以 Python 3.11 檢查全部部分。`doc-coauthoring`、`working-backwards` 承諾 Python 3.9 以上、檢查卻用 3.11 的不一致，另開 SPEC-0087 決定（改承諾、CI 加測 3.9，或改用 3.9 檢查）。本 SPEC 不改兩個套件的 README 與安裝腳本。 |
| DEC-010 | `lint.yml` 保留三項：先跑 `test_check_python.py`、`workflow_dispatch` 手動執行、`concurrency` 取消舊檢查；`requirements-lint.txt` 固定 `PyYAML` 供該測試解析 workflow。 |
| DEC-011 | 維持 DEC-001：三個套件都發 patch 版。`working-backwards` 0.3.2 的程式和 0.3.1 相同，只有版本號與變更紀錄不同。 |

## Discussion

### Q-001: 「全部」的範圍包含哪些部分？

- **Options:** (1) 全 monorepo 五個部分都修，設定放根目錄 `pyproject.toml`，有發版的套件各加 changeset；(2) 只修 `governed-engineering-skills`；(3) `governed-engineering-skills` 加上 `.github`。
- **Answer:** 採用（選項 1：整個 monorepo 五個部分都修）。
- **Result:** DEC-001。提問時說「四個套件要各自發版」有誤，查 `release-packages.json` 後實際是三個，已在 DEC-001 更正。

### Q-002: 測試檔也要修嗎？

- **Background:** 113 個追蹤中的 Python 檔裡，38 個是測試檔，75 個是技能內附腳本與工具（安裝程式、發版腳本、架構檢查工具、`check_spec.py` 等）。
- **Options:** (1) 測試檔和腳本全部修；(2) 只修這次改到的那個測試檔，取消本 SPEC；(3) 只修測試檔。
- **Answer:** 測試檔和腳本全修。
- **Result:** DEC-002。

### Q-003: 修不好的地方，可以用忽略註解或關掉規則嗎？

- **Background:** ruff 0.17 的預設規則很廣（含 TRY、PERF、FURB、SIM 等）；有些 mypy 錯誤來自平台差異，例如 Windows 沒有 `os.openpty`。
- **Options:** (1) 一律真的修好；只有確實修不了的地方（例如平台差異）才用寫明理由的 `# noqa: <規則>`／`# type: ignore[<代碼>]`，並逐條列在 SPEC；成本：工作量最大，但標準不打折；(2) 在 `pyproject.toml` 關掉和專案寫法衝突的規則（例如 TRY004、PLW1510），其餘修好；成本：要修的少很多，但等於放寬標準，也取代 SPEC-0083 DEC-009 的「其餘用 ruff 預設規則」；(3) 自動修掉 164 個，其餘全部加忽略註解；成本：最快，但等於留基準線讓舊問題通過，違反 `delivery-quality-gate`。
- **Answer:** 採用（選項 1：一律真的修好，修不了的才加寫明原因的忽略註解，逐條列在 SPEC）。
- **Result:** DEC-003。

### Q-004: 要不要讓 CI 也跑 Lint／Typecheck？

- **Background:** 目前三個 CI workflow（`release.yml`、`doc-coauthoring.yml`、`working-backwards.yml`）只跑測試和發版檢查，在 ubuntu 與 windows、Python 3.11～3.13 上跑，沒有 ruff 或 mypy。沒有 CI 把關，清乾淨之後新的問題還是會進來。
- **Options:** (1) 在 CI 加一個 Lint／Typecheck job，只在 ubuntu、Python 3.13 跑一次，有問題就擋下 PR；成本：多改一個 workflow，PR 要等這個 job，ruff 與 mypy 版本要固定；(2) 只寫在本機指令與 README，不改 CI；成本：最少改動，但只靠每次交付時有人記得跑，問題會再累積；(3) 在 CI 每個作業系統和 Python 版本都跑；成本：抓得到平台差異，但 job 數變六倍，平台差異的忽略註解也會變多。
- **Answer:** 採用（選項 1：只在 ubuntu、Python 3.13 跑一次，有問題就擋下 PR）。
- **Result:** DEC-004。

### Q-005: 檢查指令放在哪裡、怎麼讓本機和 CI 跑同一組？

- **Background:** repo 根目錄沒有建置系統（沒有 Makefile、`package.json` 或 `pyproject.toml`）。三個 CI workflow 都會先偵測改到哪個套件，只跑那個套件的工作。mypy 一次檢查全部檔案時，會因兩個同名的 `install.py`（`doc-coauthoring`、`discussion-picker-hook`）而停止，要分部分跑。根目錄的協調腳本放在 `.github/scripts/`。
- **Options:** (1) 新增 `.github/scripts/check_python.py`：依部分跑 ruff 與 mypy，本機和 CI 都只呼叫它；版本寫在 `.github/requirements-lint.txt`；新增 `.github/workflows/lint.yml`，每個 PR 和 main 的 push 都跑，不看改到哪個套件；README 加一節說明；成本：多一支腳本要維護，也要登記到 `layout.yaml` 並有自己的測試；(2) 不寫腳本，把 ruff 和 mypy 指令（mypy 分五次）直接寫在 workflow 和 README；成本：最少檔案，但同一組指令寫在兩處，日後容易不一致；(3) 照 `delivery-quality-gate` 字面在根目錄建 `scripts/check`，CI 加在現有的 `release.yml`；成本：根目錄多一個資料夾，和「協調檔放 `.github/`」的慣例不一致，而 `release.yml` 只在改到 `governed-engineering-skills` 時才跑，其他套件的 PR 會漏檢。
- **Answer:** 採用（選項 1：`.github/scripts/check_python.py` 加 `.github/requirements-lint.txt` 與 `.github/workflows/lint.yml`）。
- **Result:** DEC-005。

### Q-006: mypy 要檢查得多嚴格？

- **Background:** 2026-12-22 以 mypy 2.5.0 逐檔量 113 個追蹤中的 Python 檔（`--follow-imports=silent`）：預設規則 226 個錯誤，`--strict` 1655 個錯誤。先前量到的 169 個是另一種量法（只量 `governed-engineering-skills` 與 `.github`，未加 `--follow-imports=silent`），兩個數字不能直接相比。`--strict` 多出來的大多是「函式參數或回傳值沒寫型別」。CI 支援 Python 3.11～3.13。
- **Options:** (1) 預設規則，mypy `python_version = "3.11"`、ruff `target-version = "py311"`，以最低支援版本檢查；成本：約 226 個要修，抓不到沒寫型別的函式；(2) `strict = true`；成本：約 1655 個要修，幾乎每個函式都要補型別，工作量約七倍，改動遍及所有檔案，審查很難看出真正的修正；(3) 預設規則，但以 Python 3.13 檢查；成本：和 1 差不多，但用到 3.12、3.13 才有的功能時檢查不會發現，在 3.11 上執行才會出錯。
- **Answer:** 採用（選項 1：預設規則，以 Python 3.11 檢查）。
- **Result:** DEC-006。

### Q-007: 這麼多修改要怎麼交付？

- **Background:** 預計改動上百個檔案，修正約 600 處（ruff 約 369、mypy 約 226），另有設定檔、`check_python.py`、`lint.yml`、README 與三筆 changeset。`lint.yml` 要等全部修好才會通過。
- **Options:** (1) 一個分支、一個 PR，內部分成多個 commit：先放設定、腳本與 CI，再每個部分（五個）各一個 commit 修問題，最後放 changeset；成本：PR 很大，但可以逐個 commit 審查，出問題也能只撤銷某個部分；(2) 每個部分各開一個 PR；成本：每個 PR 較小，但 `lint.yml` 要等最後一個 PR 才會通過，前面幾個 PR 的 CI 會是紅的，而且依「一個改動一個 SPEC」要拆成多個 SPEC；(3) 一個 PR、一個 commit；成本：最省事，但審查時看不出哪個修正屬於哪個部分，出問題只能整個撤銷。
- **Answer:** 採用（選項 3：一個 PR、一個 commit）。
- **Result:** DEC-007。

### Q-008: 實作時加的 mypy 設定與型別套件要保留嗎？

- **Background:** 確認 SPEC 後實作時，為了讓 mypy 歸零，多加了 Solution 沒寫的東西：`platform = "linux"`、`mypy_path` 三個資料夾、`clang`／`gi` 兩個模組免查（`ignore_missing_imports`），以及 `requirements-lint.txt` 裡的 `types-PyYAML`、`types-pyserial`、`PyYAML`。`clang`／`gi` 的 import 共 10 處（`ast_analyzer.py` ×3、`libclang_toolchain_adapter.py` ×6、`desktop_runtime.py` ×1）。
- **Options:** (1) 全部保留，寫進 Solution（已補記），重新確認 SPEC；成本：`clang`／`gi` 的免查寫在設定檔，不在程式碼行上；(2) 拿掉 `clang`／`gi` 免查，改在那 10 行 import 加寫明原因的 `# type: ignore[import-not-found]`，列進忽略註解清單；成本：多 10 條忽略註解，要重跑一輪檢查；(3) 拿掉型別套件與免查，接受 mypy 不歸零；成本：違反 REQ-001，交付檢查會是 BLOCKED。
- **Answer:** 選 2，逐行加註解。
- **Result:** DEC-008。查證後 `clang` 的代碼要同時寫 `import-not-found` 與 `import-untyped`（本機有裝、CI 沒裝），共 9 行；`gi` 1 行只寫 `import-not-found`。

### Q-009: 承諾 Python 3.9 的兩個套件，要用哪個版本檢查？

- **Background:** code-review 發現：`doc-coauthoring/README.md`、`working-backwards/README.md` 與兩個 `Install *.sh` 都承諾「Python 3.9 以上」，但 DEC-006 以為 CI 最低支援 3.11，把全部檔案都用 3.11 檢查。這次改動沒有在這兩個套件（以及 `discussion-picker-hook`）加入 3.10 以後才有的寫法：三個套件全部檔案都能用 3.9 語法解析。`governed-engineering-skills` 本來就要求 3.11，不受影響。兩個套件的 CI 只測 3.11～3.13。
- **Options:** (1) 這三個套件改用 3.9 檢查：ruff 用 `per-file-target-version`，`check_python.py` 依部分傳 `--python-version 3.9` 給 mypy，並加測試；成本：設定與腳本多一點邏輯，要重跑一輪；之後在這三個套件用到 3.10+ 寫法會被擋下；(2) 維持 3.11，另開 SPEC 決定要不要把 README 的承諾改成 3.11 或在 CI 加測 3.9；成本：本 SPEC 不再變大，但在那之前，用到 3.10+ 寫法不會被檢查發現，3.9 使用者可能裝不起來；(3) 本 SPEC 直接把兩個 README 與 `Install *.sh` 的最低版本改成 3.11；成本：改變對使用者的承諾，只有 3.9／3.10 的使用者會被拒絕安裝，這是產品行為變更，超出「不改變程式行為」（REQ-005）。
- **Answer:** 選 2，另開 SPEC。
- **Result:** DEC-009。

### Q-010: `lint.yml` 裡 SPEC 沒寫的三項要保留嗎？

- **Background:** code-review 發現 `lint.yml` 比 DEC-004／Solution 4 多了三項：(a) 「Test the check entrypoint」步驟，先跑 `test_check_python.py`，確認檢查腳本本身沒壞；`requirements-lint.txt` 固定 `PyYAML` 就是給這一步解析 workflow 用的；(b) `workflow_dispatch`：可以在 GitHub 網頁手動執行；(c) `concurrency` 加 `cancel-in-progress`：同一個分支推了新版本時，取消還在跑的舊檢查。
- **Options:** (1) 三項都保留，寫進 Solution；成本：SPEC 多三行，CI 每次多跑約幾秒的測試；(2) 只保留 (a)，拿掉 (b)、(c)；成本：不能手動執行，連續推送時舊檢查會跑完才停，多佔 CI 時間；(3) 三項都拿掉並拿掉 `PyYAML`，完全照原 SPEC；成本：檢查腳本自己的測試只在本機跑，腳本壞掉時 CI 可能誤判通過。
- **Answer:** 三項都保留。
- **Result:** DEC-010。

### Q-011: `working-backwards` 還要發新版嗎？

- **Background:** DEC-001 決定三個套件各加一筆 changeset。接到新的 main 之後，`working-backwards` 已經沒有任何要改的程式；它的清理在 SPEC-0086、0087、0090 做完，也隨 0.3.1 發佈了。
- **Options:**
  1. 不發：拿掉 `working-backwards` 的 changeset，只發 `governed-engineering-skills` 和 `doc-coauthoring`；成本：要改 DEC-001、REQ-002、AC-002，三個 `UP036` 註解的原因維持寫在上一行。
  2. 照原決定發：`working-backwards` 出 0.3.2；成本：內容和 0.3.1 一樣，使用者更新了也沒有差別。
  3. 把 `UP036` 的原因移到同一行，再發三個套件；成本：為了移動一行註解而多發一版。
- **Answer:** 採用選項 2（照原決定發 0.3.2；內容和 0.3.1 一樣）。
- **Result:** DEC-011。在暫存副本試跑 `release.py apply-intent`，沒有程式改動也能正常產生 0.3.2。

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | 全部 git 追蹤中的 Python 檔通過 ruff（預設規則、行寬 100、`py311`）與 mypy（預設規則、Python 3.11）檢查，零問題；設定寫在 repo 根目錄 `pyproject.toml`；忽略註解只用在確實修不了的地方，每條寫明原因並列在 Solution；原因寫在同一行，只有 SPEC-0087 加的 3 條 `UP036` 寫在上一行。 |
| REQ-002 | `governed-engineering-skills`、`doc-coauthoring`、`working-backwards` 各有一筆描述本次清理的 patch changeset。 |
| REQ-003 | `.github/scripts/check_python.py` 依部分跑 ruff 與 mypy，有任何問題就以非零結束碼結束並指出部分與檔案；工具版本固定在 `.github/requirements-lint.txt`；README 說明怎麼跑。 |
| REQ-004 | `.github/workflows/lint.yml` 在每個 PR 與 main 的 push 時，於 ubuntu-latest、Python 3.13 執行 `check_python.py`，失敗就擋下 PR。 |
| REQ-005 | 修正不改變任何程式行為：既有測試全部照常通過。 |
| REQ-006 | 新檔案登記在 `.github/validation/layout.yaml`，架構閘門維持 VERIFIED；全部改動是一個 commit。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | `check_python.py` 對五個部分回報零個 ruff 問題、零個 mypy 錯誤；`pyproject.toml` 有 `line-length = 100`、`target-version = "py311"`、`python_version = "3.11"`，且沒有關掉任何 ruff 規則；每個 `noqa`／`type: ignore` 都有原因（`UP036` 在上一行，其餘在同一行），並出現在 Solution 的清單。 | 開發機 | `python .github/scripts/check_python.py`；`git grep -n "noqa\|type: ignore"` 對照清單 | PASS 2026-12-23（main b3b7081 之上）：`py -3 .github/scripts/check_python.py` → `Python checks PASSED: 5 parts`。`pyproject.toml` 有三項指定設定，沒有 `ignore`／`extend-ignore`。忽略註解 34 條，數量、檔案、行號、原因都與清單一致。`clang`／`gi` 的逐行註解在 2026-12-22 用 `mypy --no-site-packages` 模擬 CI 沒裝 `clang` 的情況驗證過，之後沒有改動。PR #102 第一次 CI 在 Linux 多報 38 個 `EXE001`（有 shebang 但 Git 沒標成可執行；Windows 沒有這種權限，ruff 在本機不檢查）；已把這 38 個檔案的 Git 模式改為 `100755`，內容不變，也沒有關規則。 |
| AC-002 | REQ-002 | 三個套件各有 changeset，各自的 release check 通過。 | 開發機 | `python .github/scripts/package_release.py detect` 與各套件 check 指令 | PASS 2026-12-23：三個套件的 release check 都通過；`package_release.py detect --base origin/main --head HEAD` → 三個套件都是 `true`。試跑 `working-backwards` 的 `apply-intent` 產生 0.3.2。 |
| AC-003 | REQ-003 | 自動測試：放一個有 ruff 問題的檔、一個有 mypy 錯誤的檔時，`check_python.py` 以非零結束並印出部分與檔名；全部乾淨時以 0 結束；兩個同名 `install.py` 不會讓 mypy 停止；執行後測試資料夾裡沒有 `.ruff_cache`、`.mypy_cache`。README 有說明章節。 | 開發機 | 新增 `.github/tests/flows/plugin-integration/monorepo/` 下的 unittest | PASS 2026-12-23：`test_check_python.py` 9 個測試通過（含在 monorepo 145 個測試內）：乾淨時結束碼 0、ruff 與 mypy 問題指出部分與檔案、同名模組各自檢查、不留快取資料夾；README 已加「Python lint and typecheck」一節。 |
| AC-004 | REQ-004 | 自動測試檢查 `lint.yml`：觸發條件含 `pull_request` 與 main 的 `push`，`runs-on: ubuntu-latest`，Python 3.13，安裝 `requirements-lint.txt`，執行 `check_python.py`；PR 上這個 job 通過。 | 開發機 | unittest；PR 的 CI 結果 | 本機部分 PASS 2026-12-23：`LintWorkflowTests` 通過（觸發條件、ubuntu-latest、Python 3.13、安裝與執行指令、版本固定）。PR #102 第一次 CI（d47125e）失敗：38 個 `EXE001`，沒有其他 ruff 或 mypy 問題；修正後（dc79e8d）「Python lint and typecheck」通過，PR 的檢查 28 個成功、3 個略過、0 個失敗（Actions run 51336264160）；合併後 main 的 Python lint 也通過。把這個 job 設為必要檢查，要由使用者在 GitHub 分支保護設定，不在本次改動內。 |
| AC-005 | REQ-005 | 修改前後都跑既有測試：governance、distribution、plugin、monorepo 測試、`assemble_plugin.py rehearse`、各套件 release check；修改後的結果不比修改前差，修改前就失敗的項目逐條列出。 | 開發機 | 與 SPEC-0084 交付檢查相同的指令 | PASS 2026-12-23：governance 105／19／17、diagnosis 10、組裝、integration、plugin、Windows artifact、本機安裝測試、rehearse、版本檢查、三個套件 release check 都通過；monorepo 145 OK（skipped=7；main 是 136 個，多的 9 個是 `test_check_python.py`）。distribution 50 個測試有 1 個失敗：`test_windows_installer_claude_target_uses_claude_plugin_commands`，是 SPEC-0084 要修的網址折行；在未修改的 `origin/main`（b3b7081）工作樹單獨跑同樣失敗。`test_install_local.ps1` 在本機 PATH 先找到 Python 2.7 時會失敗，把 Python 3 放到 PATH 最前面後通過。先前記錄的 WinError 5 偶發失敗已由 SPEC-0086、SPEC-0090 處理，這次沒有出現。 修正 `EXE001` 後重跑全部檢查：distribution 仍只有上述那 1 個失敗；`test_package_release.py` 有 2 個測試在平行執行時因 git 指令失敗而出錯，單獨重跑整個檔案 23 個全部通過，git 失敗的原因沒有查出；其餘全部通過，閘門 VERIFIED。 |
| AC-006 | REQ-006 | 架構閘門 `architecture_cli.py gate` 為 VERIFIED；分支相對 `origin/main` 只有一個 commit。 | 開發機 | `python .github/scripts/prepare_validation.py` 後跑閘門；`git rev-list --count origin/main..HEAD` | PASS 2026-12-23：`prepare_validation.py` 後跑閘門 → `PASS: VERIFIED (phase=release, exit=0)`；`git rev-list --count origin/main..HEAD` → `1`（開 PR 時）。開 PR 後不強制推送，CI 修正與證據另加 commit；PR #102 以 merge commit 合併，main 上是 2 個 commit（d47125e、dc79e8d），不是 DEC-007 原訂的 1 個。 |

## Out of Scope

- 全專案重新格式化（`ruff format`）：格式化仍只處理改到的程式碼，只有第 10 步的 hook 安裝程式整檔整理。
- 非 Python 檔（PowerShell、shell、YAML、Markdown）的 Lint。
- `doc-coauthoring`、`working-backwards` 的 Python 版本承諾：已由 SPEC-0087 改為 3.11 以上（DEC-009）。
- SPEC-0083 DEC-009 與本 SPEC DEC-001 設定位置不同（`governed-engineering-skills/pyproject.toml` 對根目錄 `pyproject.toml`），在 SPEC-0083 另行處理。

## Revision History

- 2026-12-22: 建立 SPEC，記錄量測結果，提出 Q-001。
- 2026-12-22: 記錄 Q-001（DEC-001，更正發版套件為三個），新增 REQ-002、AC-002，提出 Q-002。
- 2026-12-22: 插入並記錄「測試檔也要修嗎？」為 Q-002（DEC-002：測試檔和腳本全修）；原 Q-002 改編為 Q-003。
- 2026-12-22: 記錄 Q-003（DEC-003：一律真的修好，不關規則），提出 Q-004。
- 2026-12-22: 記錄 Q-004（DEC-004：CI 加 Lint／Typecheck job），提出 Q-005。
- 2026-12-22: 記錄 Q-005（DEC-005：`check_python.py`、`requirements-lint.txt`、`lint.yml`），量測 mypy 兩種嚴格程度，提出 Q-006。
- 2026-12-22: 記錄 Q-006（DEC-006：mypy 預設規則、以 Python 3.11 檢查），提出 Q-007。
- 2026-12-22: 記錄 Q-007（DEC-007：一個 PR、一個 commit），填寫 Solution，改寫 REQ-001～REQ-006 與 AC-001～AC-006，補上新的 mypy 量法說明與範圍外項目。
- 2026-12-22: 使用者確認 SPEC，狀態改為 confirmed。
- 2026-12-22: 交付檢查：填寫忽略註解清單與 AC 證據；補記實作時加的 mypy 設定（`platform`、`mypy_path`、`clang`／`gi` 免查）與型別資訊套件；狀態改回 working，提出 Q-008。
- 2026-12-22: 記錄 Q-008（DEC-008：`clang`／`gi` 改逐行忽略註解，忽略註解清單變 36 條）。
- 2026-12-22: 使用者重新確認 SPEC，狀態改為 confirmed。
- 2026-12-22: 依 DEC-008 實作後更新 AC-001、AC-005 證據；更正先前「改了 installer 才會失敗」的錯誤說法。
- 2026-12-22: code-review 發現檢查版本與兩個套件承諾的 Python 3.9 不一致；狀態改回 working，提出 Q-009。
- 2026-12-22: 記錄 Q-009（DEC-009：維持 3.11，版本承諾另開 SPEC-0087）。
- 2026-12-22: 依 code-review 補記：行寬只用在格式化、mypy 依資料夾分開跑、擋下 PR 需設定分支保護；提出 Q-010。
- 2026-12-22: 記錄 Q-010（DEC-010：`lint.yml` 三項都保留，更正 `PyYAML` 的用途）。執行時一併處理 code-review 的可讀性建議：`ast_analyzer.py:730`（三份）的長行改回多行、`render_architecture.py`（三份）與 `discussion-picker-hook/scripts/install.py` 的括號換行、`boundary_catalog.py:172` 合併後的 `if`、`architecture_cli.py:305`（兩份）同一行的原因由 `known defect` 改為 `missing in this mirror`；並在 repo 內用 `origin/main` 重跑 distribution 失敗的那個測試，確認它修改前也會失敗。
- 2026-12-22: 使用者確認 SPEC（含 DEC-009、DEC-010），狀態改為 confirmed。
- 2026-12-22: 開始執行後完成可讀性修正（只改格式，語法樹不變；`boundary_catalog.py` 只是 `(a and b) and c` 改成 `a and b and c`），重跑全部檢查（logs_after6），更新 AC-005 證據：distribution 那個失敗在 `origin/main` 同樣發生。
- 2026-12-22: 建立單一 commit 後補 AC-002（`detect` 三個套件都偵測到）與 AC-006（相對 `origin/main` 1 個 commit）證據。
- 2026-12-23: main 前進到 b3b7081 後重新開始；在暫存副本試接並記錄結果（9 個檔案衝突、剩 2 個 ruff 問題、忽略註解變 34 條）；狀態改回 working，提出 Q-011。
- 2026-12-23: 記錄 Q-011（DEC-011：照原決定，三個套件都發版）；新增 Solution 第 10 步；忽略註解清單依新的 main 更新為 34 條，REQ-001、AC-001 註明 3 條 `UP036` 的原因寫在上一行。現有的驗收證據是接到新 main 之前的結果，執行後要重跑。
- 2026-12-23: 使用者確認 SPEC（含 DEC-011），狀態改為 confirmed，並說「開始執行」。
- 2026-12-23: 完成第 10 步並重跑全部檢查，更新 AC-001～AC-006 證據。code-review 兩個面向都沒有發現程式問題；依結果修正過時文字：README 的 `UP036` 例外與「失敗」說法、`doc-coauthoring` 與 `working-backwards` 的 changeset 改為實際內容、指令名稱 `sync` 改為 `sync-tools`、Solution 第 5 步與 Out of Scope 補上已確認的例外。AC-004 的 PR CI 結果待補，狀態維持 confirmed。
- 2026-12-23: 開 PR #102。第一次 CI 的「Python lint and typecheck」報 38 個 `EXE001`；依 DEC-003 真的修好（Git 模式改為 `100755`），不關規則，並更新 AC-001、AC-004、AC-006 證據。
- 2026-12-24: PR #102 合併（13c3589），補 AC-004 的 CI 結果與 AC-006 的合併結果；三個套件已發佈 `governed-engineering-skills@0.29.1`、`doc-coauthoring@0.4.2`、`working-backwards@0.3.2`。狀態改為 implemented。
