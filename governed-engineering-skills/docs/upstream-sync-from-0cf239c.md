# 上游同步：mattpocock/skills 0cf239c

規格：[SPEC-0073](../../specs/SPEC-0073-upstream-sync-0cf239c.md)。

## 來源 commit

- 上次同步點：上游 `49dd158`（記錄於 [upstream-sync-from-020.md](upstream-sync-from-020.md)）。
- 本次上游：`0cf239c83ccd814b53e8d526dd7bef0e9a49aca3`（main，2026-12-16），自上次同步點起 71 個 commit。
- fork 基準：main `2f20ffb423584c1b914ee67870737209b8b56ff8`。
- 方式：`git merge -X subtree=governed-engineering-skills 0cf239c`，合併 commit 的第二個 parent 為上游 `0cf239c`（DEC-002）。下次同步可直接再做 subtree merge，git 會從 `0cf239c` 起算。

## 衝突取捨

原則（DEC-003、DEC-004）：衝突處以上游文字為準，只補回維持 fork 治理所需的段落，也就是自動工程路由、canonical SPEC、一次一題的討論、執行授權，以及原生安裝與發佈流程。

試跑與實際合併都是 19 個衝突：11 個內容衝突、7 個「fork 已刪除、上游有修改」、1 個「上游已刪除、fork 有修改」。

### 補回清單

| 檔案 | 採用上游的部分 | 補回的 fork 段落 | 理由 |
|---|---|---|---|
| `.claude-plugin/plugin.json` | 無 | `version` 1.4.0 與 governed 描述 | 發佈與 Claude Marketplace 版本屬 fork 發佈流程；上游的 1.3.2 會讓版本倒退。 |
| `AGENTS.md` | 上游整份貢獻規則（bucket、README、docs、invocation、ask-matt 地圖、em-dash、fresh context） | 開頭的 `CLAUDE.md` 指引與「工程請求一律經 `ask-matt`，`grilling` 主持討論」 | 自動工程路由。另把上游「`.claude-plugin/marketplace.json` 是本 repo 的 marketplace、其他 agent 由此安裝」改為只保留 `claude plugin validate . --strict` 的要求：fork 的 Claude Marketplace 在 repo 根目錄，套件內的 marketplace.json 依 DEC-006 不帶入。 |
| `README.md` | 無 | fork 的安裝與每個 repository 設定說明 | 上游的安裝區塊引導使用者從 `mattpocock/skills` 安裝未治理的上游外掛，與 fork 原生安裝流程衝突。 |
| `skills/engineering/ask-matt/SKILL.md` | 無（上游三處修改所在的段落在 fork 中不存在） | fork 的自動工程路由全文 | fork 以自動路由取代上游需要使用者輸入 slash command 的技能地圖；把上游地圖放回會與「使用者不需要知道或呼叫 ask-matt」及一次一題的討論衝突。fork 的「Updated upstream routes」段落已涵蓋上游新增的技能。 |
| `skills/engineering/code-review/SKILL.md` | 「Start every sub-agent with a fresh context window.」 | `engineering-risk-routing` 入口與 `formatter-governance` 段落 | 執行治理入口。 |
| `skills/engineering/implement/SKILL.md` | 擷取 ticket 時一併擷取 spec；review 本 session 所有 commit | `Governed entry gate`、SPEC 生命週期與「只在獲得授權時 commit」 | 上游改為「完成後一律 commit 再 review」，與 fork 的 commit 授權規則衝突。改寫為：獲得 commit 授權時先 commit 再 review 本 session 所有 commit；沒有授權時 review 未 commit 的工作區。同時移除自動合併進來的無條件「Once done, commit your work」。 |
| `skills/engineering/implement-spec/SKILL.md` | fresh implementer subagent、偏離時 reset 到 integration branch | 「clean」worktree 要求 | 避免 reset 覆蓋未提交的工作。 |
| `skills/engineering/improve-codebase-architecture/SKILL.md` | 「Side effects happen inline as decisions crystallize:」 | 效能主張需有校準證據的段落 | 架構治理的證據要求。 |
| `skills/productivity/grilling/SKILL.md` | 事實由 agent 查、frontier 清空才結束的兩段 | SPEC 儲存回報與一次一題的段落 | SPEC 可見性與一次一題的討論。上游段落放在 SPEC 回報段落之前，不放進其標題底下。 |
| `docs/engineering/code-review.md` | 上游「What it does」兩段（含 review 工作區） | fork 的 Availability 安裝說明 | 原生安裝流程。 |
| `docs/productivity/grilling.md` | facts／decisions 段落；「It's working if」中查事實與最後確認兩條 | 「Where it fits」標題與 spec-governance 連結 | 上游以「一輪多題、依編號回答」為檢查條件，與一次一題的討論衝突，這四條不帶入。 |

### 刪除／修改衝突（DEC-006）

- `.claude-plugin/marketplace.json`：維持刪除。放回會在外掛目錄內形成同名、版本 1.3.2 的第二份 marketplace。
- `package.json`、`package-lock.json`、`scripts/sync-plugin-version.mjs`、`.github/ISSUE_TEMPLATE/bug.yml`、`config.yml`、`idea.yml`：照 `0cf239c` 帶入。
- `CLAUDE.md`：保留 fork 版本。
- 上游新增的 43 個 `.changeset/*.md`、`.github/workflows/check.yml`、`scripts/check-frontmatter.mjs`、`CONTRIBUTING.md` 照上游帶入。

這些帶入檔案位於套件目錄內，fork 的發佈流程只讀 `plugins/governed-engineering-skills/`，GitHub Actions 只執行 repo 根目錄的 `.github`，組裝產物也不包含它們。

## 治理規則對照表（DEC-005）

完整表格見 [upstream-sync-0cf239c-governance-checklist.md](upstream-sync-0cf239c-governance-checklist.md)：758 條 fork 規則文字中 756 條在新版原文保留，2 條改為上游寫法並已說明。

## 版本（DEC-007）

附 `plugins/governed-engineering-skills/.changeset/upstream-sync-0cf239c.md`（minor）與 `release-intent.json`；合併後 Version PR 由 0.25.1 升為 0.26.0。

## 版面登記

帶入與新增的檔案已登記在 `.github/validation/layout.yaml`：文件與 in-progress 技能為 documentation，`openai.yaml`、`package*.json`、上游 `.changeset/*.md` 與 `.github/ISSUE_TEMPLATE/*.yml` 為 metadata，兩個 `.mjs` 與 `.github/workflows/check.yml` 為 tooling，SPEC-0073 為 specification。之後重新產生 `architecture/generated/adoption-readiness.*`。

## 驗證結果

| 檢查 | 結果 |
|---|---|
| 治理規則對照表 | 758 條中 756 條原文保留，2 條改寫已說明 |
| `version_governance.py check` | PASS |
| `assemble_plugin.py rehearse` | PASS，0.26.0 |
| `validate_distribution.py`、`validate_integration.py` | PASS |
| 架構、治理、驗證階梯、裝置單元測試 | 105／20／13／47／70 OK |
| 發佈套件測試 | 45 OK |
| monorepo 跨套件測試 | 95 OK |
| 外掛契約測試 | 405 OK（在未被監看的乾淨 worktree 執行；在本機工作目錄偶發 Windows 暫存檔 `PermissionError`，main 亦同） |
| `architecture_cli.py gate --phase release` | PASS（版面登記後） |
