---
spec_id: SPEC-0087
title: 套件承諾的 Python 版本與 Lint/Typecheck 檢查版本一致
status: implemented
---

# 套件承諾的 Python 版本與 Lint/Typecheck 檢查版本一致

## Problem

doc-coauthoring 和 working-backwards 告訴使用者「Python 3.9 以上就能安裝」。
SPEC-0085 新增的 Lint/Typecheck 檢查，卻用 Python 3.11 的規則檢查所有套件（SPEC-0085 DEC-009 決定保留 3.11，承諾不一致改由本 SPEC 處理）。
結果：有人寫了只有 3.10 以上才能跑的程式碼，檢查照樣通過，但用 3.9 或 3.10 的使用者會安裝失敗。
今天還沒有壞：這些套件裡每個 `.py` 都能用 3.9 的語法解析。

成功的樣子：套件對使用者承諾的 Python 版本，和自動檢查、CI 實際驗證的版本一致；違反承諾的程式碼在合併前就會被擋下。

已查證的事實（2026-12-22）：

- 承諾 3.9 的地方：
  - `doc-coauthoring/README.md:9`、`working-backwards/README.md:11`。
  - 兩個雙擊啟動器 `Install Doc Coauthoring.sh`、`Install Working Backwards.sh` 檢查 `sys.version_info < (3, 9)`。
  - 兩個 Windows 安裝入口 `doc-coauthoring/scripts/install.ps1:17`、`working-backwards/scripts/install.ps1:17` 也檢查 3.9。
- 會在使用者電腦上執行的 Python 檔：
  - `doc-coauthoring/scripts/install.py`
  - `working-backwards/scripts/install.py`
  - `discussion-picker-hook/scripts/install.py`（由上面兩個安裝程式呼叫，也被 governed-engineering-skills 的安裝程式呼叫）
  - `doc-coauthoring/skills/doc-coauthoring/scripts/validate_hackmd_note.py`（skill 執行時在使用者電腦上跑）
- 只在維護者電腦或 CI 執行的 Python 檔：`doc-coauthoring/scripts/release.py`、`working-backwards/scripts/release.py`（CI 用 3.13 跑發版步驟）。
- discussion-picker-hook 寫入的 hook 本身只是一行 `echo`，不需要 Python；只有它的安裝程式需要。
- 上述檔案都有 `from __future__ import annotations`，所以 `X | None` 這類型別寫法在 3.9 也能跑。
- CI：`.github/workflows/doc-coauthoring.yml`、`.github/workflows/working-backwards.yml` 的測試矩陣只有 3.11、3.12、3.13（Ubuntu 和 Windows）。
- governed-engineering-skills 本來就要求 3.11 以上（`governed-engineering-skills/scripts/python-runtime-selection.ps1`），不受影響。
- macOS：Xcode Command Line Tools 內建的 `/usr/bin/python3` 到 macOS 26 仍是 3.9.6。沒另外裝 Python 的 Mac 使用者就是 3.9。
- Python 3.9 已在 2025-10 停止官方支援，3.10 在 2026-10 停止。
- 本機只有 Python 3.12、3.13（另有 2.7），沒有 3.9、3.10、3.11 可直接實測。
- GitHub Actions `setup-python` 的測試矩陣仍有 3.9；ubuntu-24.04 能否裝 3.9 要在 CI 實測確認。
- SPEC-0085（分支 `claude/spec-0085-lint-typecheck-cleanup`，尚未合併）新增根目錄 `pyproject.toml`：ruff `target-version = "py311"`、mypy `python_version = "3.11"`，由 `.github/scripts/check_python.py` 依「頂層資料夾」分組執行，`.github/workflows/lint.yml` 在 CI 跑。
- ruff 支援 `per-file-target-version`；`check_python.py` 可以對某些資料夾傳 `--python-version 3.9` 給 mypy。

Q-001 之後補查的事實（2026-12-22，在 scratchpad 實測，未改 repo）：

- SPEC-0085 固定的檢查工具版本在 `.github/requirements-lint.txt`：ruff 0.17.8、mypy 2.5.0。
- mypy 2.5.0 不接受 `--python-version 3.9`，錯誤訊息是 "Python 3.9 is not supported (must be 3.10 or higher)"。也就是說 SPEC-0085 的 mypy 無法用 3.9 標準檢查。
- mypy 1.20.2（最後一個 1.x）仍接受 3.9；用它檢查 hook 安裝程式和 `validate_hackmd_note.py`：沒有錯誤。
- ruff 0.17.8 用 py39 標準檢查三個資料夾：全部通過。
- 用一個故意寫錯的小檔案實測兩個工具抓得到什麼：
  - ruff（py39）抓得到 3.10 才有的語法（`match`），以及缺少 `from __future__ import annotations` 卻用了 `X | Y` 型別。抓不到 3.10 才有的函式參數，例如 `zip(..., strict=True)`。
  - mypy 1.20.2（3.9）抓得到 `match` 和 `zip(..., strict=True)`。
- 兩個套件 CI 的 `package-validation` 工作，用矩陣裡的每個 Python 版本執行：`release.py check`、整個 `.github/tests/flows/plugin-integration/monorepo` 測試、`release.py assemble`、`release.py validate`。所以若只把 3.9 加進現有矩陣，整個 monorepo 測試和 `release.py` 都得能在 3.9 跑。
- monorepo 測試和 `.github/scripts` 用 ruff py39 檢查語法：沒有語法錯誤；但 3.9 上執行是否成功沒有實測過（本機沒有 3.9）。
- PyYAML 6.0.3（發版用）支援 3.9。
- 比較（使用者追問「選 3.11 是否也有同樣問題」）：若承諾 3.11，SPEC-0085 現有設定（ruff py311、mypy 3.11、CI 最低 3.11）已經對齊，今天不必多做事。但 mypy 2.5.0 能接受的最低版本是 3.10，工具會隨 Python 停止支援往上調；3.11 在 2027-10 停止支援後，mypy 也可能不再接受 3.11，到時同樣的落差會再出現，只是晚一年多。

DEC-002 之後補查的事實（2026-12-22）：

- 改成 3.11 後，SPEC-0085 的 ruff（py311）、mypy（3.11）和兩個套件 CI 矩陣（最低 3.11）都已對齊，不需要改，也不必等 SPEC-0085 合併。
- 使用者入口與目前的版本檢查：
  - Mac／Linux：`Install Doc Coauthoring.sh`、`Install Working Backwards.sh` 依序試 `python3`、`python`，第一個 3.9 以上的就用；都不符合時印 "Python 3.9 or newer is required. Install Python 3 and run this installer again."。
  - Linux 雙擊：`.desktop` 用 `python3` 找到 `scripts/install-gui.sh`，再呼叫上面的 `.sh`，所以走同一個檢查。
  - Windows：`.cmd` 呼叫 `scripts/install.ps1`，依序試 `py -3`、`python3`、`python`（略過 WindowsApps 假 python），都不符合時印含 python.org 連結的訊息。
  - README 也教人直接執行 `python3 working-backwards/scripts/install.py list` 等指令；`install.py` 本身沒有版本檢查。
  - `discussion-picker-hook/scripts/install.py` 沒有版本檢查。
  - `governed-engineering-skills/scripts/install-marketplace.sh` 在 Mac／Linux 提供 hook 時，挑第一個找得到的 `python3` 或 `python`，不檢查版本（約第 261 行）。所以 Mac 內建 3.9.6 今天就會被用來執行 hook 安裝程式。
- 沒有任何測試檢查「Python 3.9 or newer」這段訊息文字。
- 套件版本：doc-coauthoring 0.3.1、working-backwards 0.2.2、discussion-picker-hook 0.1.0。discussion-picker-hook 不在 `release-packages.json`，沒有自己的 changeset 與發版。
- changeset 格式：`<package>/.changeset/<name>.md`，front matter 寫 `"<package>": patch|minor|major`。`release.py` 的 major 會把 0.x 變成 1.0.0、minor 變成 0.(x+1).0；CHANGELOG 有 "Breaking Changes" 段落。
- PR #92（SPEC-0086，尚未合併）也修改 `doc-coauthoring/scripts/install.py`、`working-backwards/scripts/install.py` 和兩個套件的 `.changeset/`。若本 SPEC 也改這些檔案，實作要在 PR #92 合併後再開始，避免衝突。

## Solution

前提：PR #92（SPEC-0086）也改兩個 `install.py` 與 `.changeset/`，目前未合併。實作在 PR #92 合併後，從最新的 `main` 開始。本 SPEC 不需要 SPEC-0085 的檔案，不必等它。

1. 先寫測試（會失敗）：
   - 三個 `install.py` 用舊版 Python 執行時，印出需要 3.11 的訊息並以代碼 1 結束（測試以模擬的 `sys.version_info` 執行）。
   - 兩個 `.sh`：`python3` 太舊但有 `python3.12` 時改用 `python3.12`；全部太舊時印訊息並以代碼 1 結束。
   - 兩個 `install.ps1`：只有 3.10 時印訊息並以代碼 1 結束。
   - 三個 `install.py` 都能用 Python 3.9 語法讀懂（`ast.parse(..., feature_version=(3, 9))`）。
2. 改程式：
   - 三個 `install.py` 在 `from __future__ import annotations` 之後、其他 import 之前加版本檢查與註解。
   - 兩個 `.sh` 的版本檢查改為 3.11，搜尋順序改為 `python3`、`python`、`python3.14`、`python3.13`、`python3.12`、`python3.11`。
   - 兩個 `install.ps1` 的版本檢查改為 3.11。
   - 兩個 README 改成 3.11。
3. 兩個套件各新增一份 `minor` changeset 與 release intent，內容放在「Breaking Changes」。
4. 跑 monorepo 測試、兩個 `release.py check`、Lint／Typecheck，推上 PR 讓 CI（Ubuntu、Windows × 3.11／3.12／3.13）驗證。

使用者看到的訊息（英文，和現有訊息一致；`{found}` 是偵測到的版本，launcher 找不到合用 Python 時不列版本）：

`Python 3.11 or newer is required (found {found}). Install it from https://www.python.org/downloads/ and run this installer again.`

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | （已被 DEC-002 取代）doc-coauthoring、working-backwards（以及它們呼叫的 discussion-picker-hook 安裝程式）維持對使用者承諾 Python 3.9 以上；README、`.sh` 啟動器、`install.ps1` 的版本檢查不變，改讓檢查與 CI 跟上這個承諾。 |
| DEC-002 | 取代 DEC-001：doc-coauthoring、working-backwards 與 discussion-picker-hook 安裝程式對使用者的承諾提高到 Python 3.11 以上，和 SPEC-0085 的 ruff／mypy 設定及 CI 最低版本一致。只有舊版 Python（例如 Mac 內建 3.9.6、Ubuntu 22.04 的 3.10）的使用者要先自行安裝 3.11 以上。 |
| DEC-003 | Q-002（用什麼方式確保能在 3.9 跑）因 DEC-002 不再適用，撤回不答。 |
| DEC-004 | 四個安裝入口（兩個 `.sh`、兩個 `install.ps1`）的檢查改為 3.11；三個 `install.py`（doc-coauthoring、working-backwards、discussion-picker-hook）最前面也加同樣的版本檢查，Python 太舊時印出「需要 Python 3.11 以上」的清楚訊息並結束。`install.py` 的修改在 PR #92 合併後才開始。 |
| DEC-005 | 兩個套件的 `.sh` 啟動器先試 `python3`、`python`，都不到 3.11 時再依序試 `python3.14`、`python3.13`、`python3.12`、`python3.11`，用第一個 3.11 以上的。Windows `install.ps1` 的搜尋順序不變。governed-engineering-skills 的 `install-marketplace.sh` 不改。 |
| DEC-006 | doc-coauthoring 與 working-backwards 各寫一份 `minor` changeset 與 release intent（0.3.1 → 0.4.0、0.2.2 → 0.3.0），CHANGELOG 內容放在「Breaking Changes」。若 PR #92 的 `patch` changeset 仍未發版，合併後的 release intent 取最高的 `minor`。discussion-picker-hook 沒有自己的版本，隨兩個套件下一次發版送出。 |
| DEC-007 | 三個 `install.py` 的版本檢查旁加註解，說明這個檔案的語法要維持 Python 3.9 讀得懂，版本檢查才能執行；並在 monorepo 測試加一個測試，用 `ast.parse(..., feature_version=(3, 9))` 確認三個 `install.py` 都能用 3.9 語法讀懂。 |

## Discussion

### Q-001: 這兩個套件要對使用者承諾哪個 Python 版本？

- **Options:** (1) 維持 3.9 以上，讓檢查和 CI 跟上承諾：Mac 內建 Python 可直接安裝；SPEC-0085 設定要對三個資料夾改用 3.9 規則、實作等 SPEC-0085 合併、這些檔案不能用 3.10 以後的寫法；(2) 提高到 3.11：設定最簡單；內建 Python 的 Mac、Ubuntu 22.04、RHEL 9／Debian 11 使用者要先裝新版 Python，README 與四個安裝入口要改，對使用者是破壞性變更；(3) 提高到 3.10：Mac 內建 Python 仍被排除、3.10 已停止支援、檢查仍是 3.11 不一致；(4) 只寫文件提醒：幾乎無工作，但檢查不擋、問題還在。
- **Answer:** 維持 3.9
- **Result:** DEC-001

### Q-001 追問：選 3.11 是否也有同樣問題？

- **Answer（我的說明）:** 今天不會：SPEC-0085 的 ruff、mypy 與 CI 最低版本都是 3.11，已對齊。但工具會隨 Python 停止支援調高最低版本；3.11 在 2027-10 停止支援後，同樣的落差可能再出現。
- **使用者決定:** 改回 3.11
- **Result:** DEC-002（取代 DEC-001）

### Q-002: 要用什麼方式確保這些檔案真的能在 3.9 跑？

- **Options:** (1) ruff 3.9＋CI 用 3.9 跑測試；(2) ruff 3.9＋舊版 mypy 1.20.2；(3) 只改 ruff；(4) 三種都做。
- **Answer:** 未回答；DEC-002 改為 3.11 後此題不再適用。
- **Result:** DEC-003

### Q-003: Python 太舊的使用者，要在哪些地方被擋下並看到清楚訊息？

- **Options:** (1) 四個安裝入口改 3.11，三個 `install.py` 最前面也加檢查：每條路都有清楚訊息；多改三個檔案與測試，要等 PR #92；(2) 只改四個入口：工作最少；直接跑 `install.py` 或經 governed 裝 hook 時不擋；(3) 四個入口＋governed `install-marketplace.sh` 只挑 3.11 以上：多動一個套件與發版；直接跑 `install.py` 仍不擋。
- **Answer:** 入口加 install.py
- **Result:** DEC-004

### Q-004: Mac／Linux 的 `.sh` 啟動器要不要多找 `python3.11`、`python3.12` 這類有版本號的指令？

- **Options:** (1) 兩個 `.sh` 在 `python3`、`python` 之後再試 `python3.14`～`python3.11`，governed 不改：已裝新版的使用者直接成功；兩個 `.sh` 與測試要改、日後新版本要加進清單；(2) 只找 `python3`、`python`，在訊息裡教使用者：不改搜尋；已裝 3.11 的 Ubuntu 22.04／RHEL 9 使用者仍被擋、容易困惑；(3) 選項 1＋governed `install-marketplace.sh` 同樣搜尋：三條路一致；多動一個套件與發版。
- **追問:** 使用者問兩者差在哪；已用 Ubuntu 22.04（`python3` 是 3.10、另裝 `python3.11`）的例子說明。
- **Answer:** 多找有版本號的指令（建議），採用
- **Result:** DEC-005

### Q-005: 這次改動要讓兩個套件升哪一級版本？

- **Options:** (1) 兩個套件都升 `minor`，CHANGELOG 寫在「Breaking Changes」：符合 0.x 慣例；各寫一份 changeset；(2) 升 `major` 到 1.0.0：最醒目；等於順帶宣告穩定版；(3) 升 `patch`：變動最小；使用者會誤以為只是小修正。
- **Answer:** 升 minor
- **Result:** DEC-006

### Q-006: `install.py` 的版本檢查擋不住 3.11 才有的語法，要怎麼處理？

- **Options:** (1) 只寫註解：最省事；沒有自動檢查；(2) 註解＋`ast.parse(feature_version=(3, 9))` 小測試：CI 自動擋、不用舊 Python、不等 SPEC-0085；多一個測試檔，極少數語法可能漏抓；(3) 註解＋ruff 對三檔用 py39：Lint 就擋；要等 SPEC-0085、設定出現兩種版本；(4) 不處理：舊 Python 使用者只看到 `SyntaxError`。
- **Answer:** 加小測試
- **Result:** DEC-007

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | `doc-coauthoring/README.md` 與 `working-backwards/README.md` 寫明需要 Python 3.11 以上，不再提 3.9。 |
| REQ-002 | `Install Doc Coauthoring.sh`、`Install Working Backwards.sh` 依序試 `python3`、`python`、`python3.14`、`python3.13`、`python3.12`、`python3.11`，用第一個 3.11 以上的；都不符合時印出需要 3.11 與 python.org 連結的訊息，以代碼 1 結束。 |
| REQ-003 | 兩個 `scripts/install.ps1` 只接受 3.11 以上；都不符合時印出需要 3.11 與 python.org 連結的訊息，以代碼 1 結束。搜尋順序不變。 |
| REQ-004 | `doc-coauthoring/scripts/install.py`、`working-backwards/scripts/install.py`、`discussion-picker-hook/scripts/install.py` 開頭檢查 Python 版本；低於 3.11 時印出含偵測版本的訊息到 stderr，以代碼 1 結束，不做任何安裝動作。檢查旁有註解說明檔案語法須維持 3.9 可讀。 |
| REQ-005 | monorepo 測試確認上述三個 `install.py` 能用 Python 3.9 語法讀懂。 |
| REQ-006 | doc-coauthoring 與 working-backwards 各有一份 `minor` changeset 與 release intent，CHANGELOG 摘要放在「Breaking Changes」，說明最低 Python 改為 3.11。 |
| REQ-007 | Python 3.11 以上時，安裝、更新、切換、回復、移除與 hook 安裝的行為和現在相同。 |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | 兩個 README 寫 3.11，搜尋不到 `3.9` | 開發機 | `git grep -n "3\.9" doc-coauthoring/README.md working-backwards/README.md` 無結果 || 2026-12-23：`git grep -n "3\.9"` 兩個 README 無結果；`test_readmes_promise_python_3_11` 通過。 |
| AC-002 | REQ-002 | 假 `python3` 回報 3.10、假 `python3.12` 回報 3.12 時，`.sh` 用 `python3.12` 執行安裝程式；全部太舊時輸出含 "Python 3.11 or newer is required" 與 python.org，代碼 1 | 開發機 | monorepo unittest（Linux CI 執行；用假的 Python 指令） || 2026-12-23：`test_posix_launchers_find_a_versioned_python_when_python3_is_old`、`test_posix_launchers_explain_when_every_python_is_old` 在 Windows（Git Bash）通過；假 Python 執行啟動器自己的版本判斷並模擬 3.9／3.10／3.12。把門檻暫改回 `(3, 10)` 時這些測試失敗，證明有測到 3.11 門檻。2026-12-23：PR #95 CI 在 ubuntu-latest × Python 3.11／3.12／3.13 的 Doc package、Working backwards package、Governance job 全部通過（run 51224897160、51224897093、51224897172）。 |
| AC-003 | REQ-003 | 只有回報 3.10 的假 Python 時，`install.ps1` 輸出含 "Python 3.11 or newer is required"，代碼 1 | 開發機 | monorepo unittest（Windows 執行） || 2026-12-23：`test_windows_launchers_refuse_python_3_10` 在 Windows 通過；門檻暫改回 `(3, 10)` 時失敗。 |
| AC-004 | REQ-004 | 以模擬 `sys.version_info = (3, 10, 0)` 執行三個 `install.py`：stderr 含 "Python 3.11 or newer is required (found 3.10.0)"，代碼 1，暫存的家目錄沒有任何新檔案 | 開發機 | monorepo unittest || 2026-12-23：`test_installers_stop_on_old_python_before_touching_the_home` 通過（三個 `install.py`；stderr 含 "(found 3.10.0)"、代碼 1、家目錄為空）。 |
| AC-005 | REQ-005 | 三個 `install.py` 以 `ast.parse(..., feature_version=(3, 9))` 解析成功；同一測試對含 `match` 的範例文字解析失敗，證明檢查有效 | 開發機 | monorepo unittest || 2026-12-23：`test_installers_stay_readable_by_python_3_9` 通過；同測試確認含 `match` 的範例會被擋。 |
| AC-006 | REQ-006 | `release.py check` 對兩個套件都通過；release intent 的 bump 是 `minor`，「Breaking Changes」有最低 Python 3.11 的說明 | 開發機 | `python doc-coauthoring/scripts/release.py check`、`python working-backwards/scripts/release.py check` || 2026-12-23：`release.py check` 兩個套件都 exit 0；release intent `bump: minor`，「Breaking Changes」寫明需要 3.11（目前版本 0.3.2、0.2.3，升 minor 後為 0.4.0、0.3.0）。 |
| AC-007 | REQ-007 | 現有 monorepo 測試全部通過；GitHub CI 兩個套件在 Ubuntu、Windows × 3.11／3.12／3.13 全綠 | 開發機 | `python -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py" -v`；PR CI || 2026-12-23：本機 Windows／Python 3.13 完整 monorepo 測試 122 個通過（7 個依平台跳過）；架構 release gate PASS: VERIFIED。2026-12-23：PR #95 CI 27 項通過、0 項失敗、3 項依設計跳過（release、Version engineering package 只在 main 跑）；兩個套件在 Ubuntu、Windows × 3.11／3.12／3.13 全綠。 |

## Out of Scope

- governed-engineering-skills 的 Python 版本（已要求 3.11 以上）。
- SPEC-0085 本身的內容與決定（DEC-009 保留 3.11）。
- SPEC-0086（安裝程式重新命名的偶發失敗）。
- SPEC-0085 的 ruff／mypy 設定與 CI 矩陣（已是 3.11，不改）。
- governed-engineering-skills 的 `install-marketplace.sh`／`.ps1`（DEC-005：不改）。它在 Mac／Linux 用 3.9 的 `python3` 裝 hook 時，hook 安裝程式會印出需要 3.11 的訊息，governed 會記一行「setup did not complete」，外掛本身仍裝好。
- `doc-coauthoring/skills/doc-coauthoring/scripts/validate_hackmd_note.py` 不加版本檢查（由 Claude 在使用者電腦上執行，不是安裝入口）。
- 已安裝舊版的使用者不會被強制升級。
- 工具日後不再支援 3.11 時的處理（屆時另開 SPEC）。

## Revision History

- 2026-12-22: 建立；記錄已查證事實與 Q-001。
- 2026-12-22: Q-001 答「維持 3.9」→ DEC-001；補查 mypy／ruff 對 3.9 的實測事實；提出 Q-002。
- 2026-12-22: 使用者追問後改回 3.11 → DEC-002 取代 DEC-001；Q-002 撤回（DEC-003）；補查入口與發版事實；提出 Q-003。
- 2026-12-22: Q-003 答「入口加 install.py」→ DEC-004；提出 Q-004。
- 2026-12-22: Q-004 答「多找有版本號的指令」→ DEC-005；補查 hook 隨套件發版的方式；提出 Q-005。
- 2026-12-22: Q-005 答「升 minor」→ DEC-006；提出 Q-006。
- 2026-12-22: Q-006 答「加小測試」→ DEC-007；討論完成，填寫 Solution、Requirements、Acceptance Criteria、Out of Scope，等待使用者確認。
- 2026-12-22: 使用者確認 SPEC → status: confirmed。尚未「開始執行」。
- 2026-12-23: 使用者說「開始執行」；PR #92 合併後從 main 89a2886 開始。PR #92 與其 Version PR 已把版本發到 doc-coauthoring 0.3.2、working-backwards 0.2.3，所以 DEC-006 的 minor 實際是 0.3.2 → 0.4.0、0.2.3 → 0.3.0。在 `.github/validation/layout.yaml` 登記本 SPEC（release gate 要求）。三個 `install.py` 的檢查行加 `# noqa: UP036`，因為 SPEC-0085 的 ruff 目標是 3.11，會把這段給舊 Python 用的檢查當成多餘。填入驗收證據（CI 待 PR）。
- 2026-12-23: PR #95 CI 全部通過，補上 AC-002（Linux）與 AC-007 的 CI 證據 → status: implemented。hook 安裝程式原本就有的 5 項 ruff 問題與 2 處排版，使用者決定留給 SPEC-0085 處理。
