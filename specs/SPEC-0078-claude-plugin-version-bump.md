---
spec_version: 1
spec_id: SPEC-0078
revision: 3
status: confirmed
change_set: claude-plugin-version-bump
working_id: WORKING-SPEC-claude-plugin-version-bump
task_ref: claude-plugin-version-bump
branch_ref: fix/claude-plugin-version-bump
---

# 每次發版都讓已安裝的 Claude Code 外掛收到更新

## Problem

`governed-engineering-skills` 發版後，本機安裝的 Claude Code 外掛 `mattpocock-skills@mattpocock` 一直收不到新內容。例如 0.27.0 加入的 `delivery-quality-gate`，在已安裝的外掛裡找不到。

已查證的事實（2026-12-21）：

- `~/.claude/plugins/installed_plugins.json`：`mattpocock-skills@mattpocock` 安裝於 2026-11-28，版本 `1.4.0`，commit `b5ed154`。marketplace `mattpocock`（GitHub `ShinWeiPeng/skills`）已在 2026-12-21 刷新，但快取目錄仍是 `cache/mattpocock/mattpocock-skills/1.4.0`，裡面沒有 `delivery-quality-gate`。
- Claude Code 依 plugin 的「version」判斷有沒有更新：先看 `plugin.json` 的 `version`，再看 marketplace 項目的 `version`，兩者都沒有才用來源的 commit SHA。version 沒變時，`claude plugin update` 回報已是最新版，不換檔案。來源：https://code.claude.com/docs/en/plugins/loading.md#how-claude-code-computes-the-version 、 https://code.claude.com/docs/en/plugins/loading.md#versions-and-updates 。
- `governed-engineering-skills/.claude-plugin/plugin.json` 的 `version` 從 SPEC-0068（DEC-003：Claude 外掛版本與 Codex 外掛 SemVer 各自獨立）起固定在 `1.4.0`；根目錄 `.claude-plugin/marketplace.json` 的項目沒有 `version`。
- 套件正式版本來源是 `governed-engineering-skills/plugins/governed-engineering-skills/package.json`（目前 `0.27.0`，見 `release-packages.json` 的 `version_file`）。發版時 `version_governance.py apply-intent` 只把新版本寫進 `package.json`、`.codex-plugin/plugin.json`、`release-state.json` 與 CHANGELOG，不碰 `.claude-plugin/plugin.json`。
- `governed-engineering-skills/package.json`（`1.3.2`）與 `scripts/sync-plugin-version.mjs` 是上游 npm/changesets 流程留下的檔案，monorepo 發版不會執行。
- `doc-coauthoring/scripts/release.py` 發版時會同時更新它的 `.claude-plugin/plugin.json`，所以這個問題只出在 `governed-engineering-skills`。
- 發版指紋（production fingerprint）只涵蓋外掛殼層與 promoted skills，不含套件根目錄的 `.claude-plugin/plugin.json`；發版時改它不會讓指紋檢查要求新的 changeset。
- 使用者的 marketplace 讀的是 GitHub 預設分支 `main` 上的 `./governed-engineering-skills`；Version PR 合併進 `main` 後，外掛內容與 manifest 版本會一起出現。

## Solution

Claude 外掛維持自己的版號線（不跟套件版號一致，延續 SPEC-0068 DEC-003），但每次發版都依本次發版的 bump 等級一起升：套件 `patch` 就把 Claude 版本的 PATCH 加一，`minor`／`major` 同理。例如下一次 patch 發版：套件 0.27.0 → 0.27.1，Claude 外掛 1.4.0 → 1.4.1。

做法：`version_governance.py` 的 `apply_release` 多接一個可選的 Claude manifest 路徑；有給時，在寫檔前先讀取並驗證它的版本是穩定 SemVer，用同一個 bump 算出新版本，和 `package.json`、`.codex-plugin/plugin.json` 一起寫入。`apply-intent`（`release-packages.json` 的 `apply` 指令）走 `apply_pending_intent`：當外掛根目錄位在套件的 `plugins/` 底下（實際 repo 的佈局），就使用套件根的 `.claude-plugin/plugin.json`；這個佈局下檔案不存在或版本不合法時，發版直接失敗、不寫任何檔案。獨立的測試佈局（外掛根不在 `plugins/` 底下）不碰 Claude manifest，既有測試行為不變。Claude manifest 不在發版指紋內，改它不需要額外 changeset。

本變更改到外掛殼層的 `scripts/version_governance.py`，依規則加一個 `patch` changeset；下一次 Version PR 會把套件升到 0.27.1、Claude 外掛升到 1.4.1，使用者更新後就會拿到 0.27.0 起累積的內容（含 `delivery-quality-gate`）。`docs/versioning.md` 與外掛 `AGENTS.md` 補一句：發版同時升 Claude manifest 版本。

## User Stories

- 維護者合併 Version PR 後，使用者執行 `claude plugin update mattpocock-skills@mattpocock` 就能拿到這次發布的 skills。

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | `governed-engineering-skills` 每次發版（`apply-intent`）都把 `governed-engineering-skills/.claude-plugin/plugin.json` 的 `version` 依本次 bump 等級升一級。 |
| REQ-002 | `.github/tests/flows/plugin-integration/monorepo` 有契約測試，發版後 Claude manifest 版本未改變或未依 bump 升級時失敗。 |
| REQ-003 | 實際套件佈局下 Claude manifest 缺少或版本不是穩定 SemVer 時，`apply-intent` 失敗且不寫入任何發版檔案。 |
| REQ-004 | 交付時附上使用者更新本機已安裝外掛的步驟。 |

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 待決定：Claude 外掛版本的計算方式。 |
| DEC-002 | 維持獨立版號，每次發版依本次 bump 等級一起升（1.4.0 起算）。取代 DEC-001。 |
| DEC-003 | 使用者檢視第 2 版規格後明確指示「開始執行」。 |

## Acceptance Criteria

| ID | Criterion |
|---|---|
| AC-001 | 在暫存目錄建出 `<套件>/plugins/governed-engineering-skills` 與 `<套件>/.claude-plugin/plugin.json`（1.4.0）的佈局，放一個 `patch` release intent，執行 `version_governance.py --root <外掛根> apply-intent` 後 Claude manifest 版本為 1.4.1；`minor` 時為 1.5.0。 |
| AC-002 | 同一佈局下 Claude manifest 不存在時，`apply-intent` 回傳非零，`package.json`、`.codex-plugin/plugin.json`、`release-state.json` 與 CHANGELOG 都沒有被改。 |
| AC-003 | 契約測試確認 `release-packages.json` 中 `governed-engineering-skills` 的 `apply` 指令就是 `version_governance.py apply-intent`，即測試覆蓋的入口就是發版實際用的入口。 |
| AC-004 | 既有測試全數通過：`python -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py"`、`governed-engineering-skills` 的 `test_version_governance.py`，以及 `version_governance.py check`。 |
| AC-005 | 新增 `patch` changeset，`docs/versioning.md` 與外掛 `AGENTS.md` 說明發版會同時升 Claude manifest 版本。 |

## Out of Scope

- 不改外掛名稱 `mattpocock-skills` 與 marketplace 名稱 `mattpocock`。
- 不刪除上游留下的 `package.json`（1.3.2）與 `sync-plugin-version.mjs`。
- 不改 `doc-coauthoring`、`working-backwards` 的發版流程。
- 不在本變更中發布新版本或修改使用者本機的外掛安裝。

## Discussion Context

### DISC-001: 任務來源

另一個 session 在討論 SPEC-0077（效能最佳化 skill）時，使用者問 `delivery-quality-gate` 何時觸發；調查發現已安裝外掛根本沒有這個 skill，於是開出本任務：找出原因、讓每次發版都升 Claude manifest 版本、加契約測試、提供更新步驟。

### DISC-002: 版本計算方式（DEC-001 → DEC-002）

提出三個選項：(1) 獨立版號照 bump 升；(2) 與套件同版號（會從 1.4.0 倒退到 0.28.0，並推翻 SPEC-0068 DEC-003）；(3) 拿掉 version 改用 commit SHA（未發版的 commit 也會被當成更新）。使用者選 1。
