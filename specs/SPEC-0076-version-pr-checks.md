---
spec_version: 1
spec_id: SPEC-0076
revision: 6
status: confirmed
change_set: version-pr-checks
working_id: WORKING-SPEC-e7b0ba95b129-version-pr-checks
task_ref: version-pr-checks
branch_ref: main
---

# 機器人開的 Version PR 能正常跑 PR 檢查

## Problem

Release workflow 在 main 上開出的 Version PR（`plugin-release/*` 分支），PR 檢查每次都是 0 個工作就失敗，維護者只能手動核准或重跑，或直接帶著紅色檢查合併。

已查證的事實：

- `.github/scripts/package_release.py` 的 `update_version_pr` 用 workflow 預設的 `GITHUB_TOKEN`（`GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}`）推送 `plugin-release/<package>` 分支，再用 `gh pr create`／`gh pr edit` 開 PR；PR 作者是 `app/github-actions`。
- #78、#80、#81、#82 的 PR 檢查（Release、Doc coauthoring、Working backwards）觸發者都是 `github-actions[bot]`，check suite 結論 failure、check run 數 0。#78 先停在 `action_required`，核准後仍 0 個工作；由維護者重跑後全部通過。
- 真正的驗證在開 PR 之前已於 main 上的 Release 執行過（例如 run [REDACTED: personal data] 全綠），所以這些紅色檢查不代表程式有問題，但會讓人無法分辨真失敗。
- main 沒有分支保護與 ruleset，紅色檢查不會擋合併。repo 是公開的個人 repo；`default_workflow_permissions` 是 `read`。
- 三個 workflow 都接受 `pull_request` 與 `workflow_dispatch`；scope 工作在沒有 base 時檢查全部套件。
- 三個 workflow（`release.yml`、`doc-coauthoring.yml`、`working-backwards.yml`）各有一個版本工作，都設 `GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}` 並執行 `package_release.py version`／`publish`。
- `package_release.py` 用 `git push origin` 推分支；`actions/checkout` 預設把 `GITHUB_TOKEN` 存成 git 憑證，所以只換 `GH_TOKEN` 不夠，checkout 也要用同一個 token，PR 的 synchronize 事件才不是由 `GITHUB_TOKEN` 觸發。

## Solution

三個 workflow 的版本工作先用 `actions/create-github-app-token` 以 GitHub App 換一個短效 token，`actions/checkout` 與 `GH_TOKEN` 都改用這個 token；推送 `plugin-release/*` 分支、建立或更新 Version PR、發佈都以 App 身分進行，PR 檢查因此由 App 觸發而正常執行。App 只安裝在本 repo，權限為 Contents 與 Pull requests 讀寫。App ID 存成 repository variable `RELEASE_APP_ID`，私鑰存成 secret `RELEASE_APP_PRIVATE_KEY`。

換 token 之前先檢查兩項設定都存在；缺任何一項，版本工作立即失敗並寫明缺哪一項。換 token 失敗（私鑰錯誤、App 未安裝或被移除）也直接失敗。不退回 `GITHUB_TOKEN`。

維護者設定步驟寫在 `.github/RELEASE-APP.md`，並由根 `README.md` 說明 `.github/` 的段落連過去。本變更只動根 `.github/` 與根 README，依 README 規則不升任何套件版本。上線順序：維護者先依文件建好 App 與兩項設定，再合併本變更；否則合併後的第一次版本工作會依設計失敗。

## User Stories

- 維護者合併 Version PR 前，能看到這個 PR 自己的檢查真的跑過並通過，不必手動核准或重跑。

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | Release workflow 建立或更新 Version PR 後，該 PR 的套件檢查要實際執行（工作數大於 0）並回報結果，不需維護者手動核准或重跑。 |
| REQ-002 | 三個 workflow 的版本工作都以 GitHub App 短效 token 進行 checkout、推送、建立／更新 PR 與發佈，不再使用 `GITHUB_TOKEN` 做這些寫入。 |
| REQ-003 | repo 內有維護者設定步驟：建立 App、設定權限、安裝到本 repo、存 `RELEASE_APP_ID` 與 `RELEASE_APP_PRIVATE_KEY`。 |
| REQ-004 | `RELEASE_APP_ID` 或 `RELEASE_APP_PRIVATE_KEY` 缺少時，版本工作在換 token 前失敗並寫明缺少的名稱；換 token 失敗時版本工作失敗；任何情況都不退回 `GITHUB_TOKEN`。 |

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | 待決定：Version PR 用哪種身分建立或觸發檢查。 |
| DEC-002 | 採用 GitHub App token：版本工作以 `actions/create-github-app-token` 換短效 token，checkout 與 `GH_TOKEN` 都用它。取代 DEC-001。 |
| DEC-003 | 待決定：App 設定不存在或換 token 失敗時，版本工作要怎麼處理。 |
| DEC-004 | 直接失敗：設定缺少或換 token 失敗時版本工作停下並寫明原因，不退回 `GITHUB_TOKEN`。取代 DEC-003。 |

## Discussion Context

### DISC-001: 任務來源與討論方式

- **Situation:** 0.27.0 版本 PR #82 的三個檢查都是 0 個工作就失敗；我說明可能是預設 `GITHUB_TOKEN` 造成，可另開任務根治。
- **Question:** 這次討論要用哪個技能？
- **Options and tradeoffs:** (1) ask-matt：先談 SPEC，等「開始執行」才動檔案；(2) working-backwards；(3) doc-coauthoring。
- **User answer:** `ask-matt`
- **Explicit rationale:** not stated
- **Resulting impact:** REQ-001, DEC-001, AC-001.

### DISC-002: Version PR 的身分

- **Situation:** 預設 `GITHUB_TOKEN` 開的 PR，檢查都是 0 個工作就失敗。
- **Question:** Version PR 要用哪種身分建立或觸發檢查？
- **Options and tradeoffs:** (1) GitHub App token：建立並安裝一個 GitHub App，存 App ID 與私鑰為 secret，workflow 用 actions/create-github-app-token 換短效 token 推分支、開 PR（建議）；(2) Fine-grained PAT：你建立一個只限本 repo 的個人 token 存成 secret；設定最快，但綁你的帳號且會過期；(3) 不用 secret：照舊用 GITHUB_TOKEN 開 PR，再用 workflow_dispatch 對 plugin-release 分支補跑三個檢查；舊的 0 工作紅色檢查仍會留在 PR 上；(4) 維持現狀：只在文件寫明手動重跑步驟。
- **User answer:** `GitHub App token`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-002, REQ-002, REQ-003, AC-002, AC-003; DEC-003 新增待決定。

### DISC-003: App 設定缺少或換 token 失敗時的處理

- **Situation:** 採用 GitHub App token 後，需要決定設定缺少或失效時的行為。
- **Question:** App 設定不存在或換 token 失敗時，版本工作要怎麼處理？
- **Options and tradeoffs:** (1) 直接失敗：版本工作停下，錯誤訊息寫明缺少 RELEASE_APP_ID 或 RELEASE_APP_PRIVATE_KEY；問題不會悄悄回來，但設定好之前無法開 Version PR 或發佈（建議）；(2) 退回 GITHUB_TOKEN 並發出警告：發佈永遠不被擋，但 PR 檢查又會變成 0 個工作，只有 workflow 摘要裡的警告提醒；(3) 只有設定完全缺少時退回 GITHUB_TOKEN；設定存在但換 token 失敗（例如私鑰過期或 App 被移除）就直接失敗。
- **User answer:** `直接失敗`
- **Explicit rationale:** not stated
- **Resulting impact:** DEC-004, REQ-004, AC-004；上線前需先建好 App。

## Acceptance Criteria

| ID | Requirements | Criterion | Validation Method | Evidence |
|---|---|---|---|---|
| AC-001 | REQ-001 | 下一個由 Release 開出的 Version PR，三個 PR 檢查都有實際工作並通過，期間沒有人核准或重跑。 | 觀察下一個 Version PR 的 check suites | `gh api .../check-suites` 的工作數與結論 |
| AC-002 | REQ-002 | 三個 workflow 的版本工作都有 `actions/create-github-app-token` 步驟，checkout 的 `token` 與 `GH_TOKEN` 都引用其輸出，版本工作內不再出現 `secrets.GITHUB_TOKEN`。 | monorepo 合約測試解析三個 workflow | unittest 輸出 |
| AC-004 | REQ-004 | 三個版本工作在換 token 步驟之前都有檢查步驟，兩項設定任一為空就以非零結束並輸出缺少的名稱；版本工作內沒有任何退回 `GITHUB_TOKEN` 的寫法。 | monorepo 合約測試解析三個 workflow | unittest 輸出 |
| AC-003 | REQ-003 | 設定步驟文件存在，列出 App 權限、安裝範圍、`RELEASE_APP_ID` 與 `RELEASE_APP_PRIVATE_KEY`。 | monorepo 合約測試檢查文件內容 | unittest 輸出 |

## Acceptance Mapping

```json
{
  "AC-001": {"evidence_claims": ["host-semantics"], "rationale": "維護者建好 App 並合併後，觀察下一個 Release 開出的 Version PR，以 gh api 讀 check suites 的工作數與結論；需真實 GitHub 環境，無法在本機重現。"},
  "AC-002": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行 monorepo 合約測試，解析三個 workflow 的版本工作步驟與 token 引用。"},
  "AC-003": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行 monorepo 合約測試，檢查 .github/RELEASE-APP.md 列出權限、安裝範圍與兩項設定名稱，且根 README 連到它。"},
  "AC-004": {"evidence_claims": ["host-semantics"], "rationale": "在主機執行 monorepo 合約測試，確認檢查步驟位於換 token 之前、缺值時非零結束並輸出名稱，且沒有退回 GITHUB_TOKEN。"}
}
```

## Relationships

| Source | Relation | Target |
|---|---|---|
| REQ-001 | depends_on | DEC-001 |
| DEC-002 | supersedes | DEC-001 |
| REQ-002 | depends_on | DEC-002 |
| REQ-003 | depends_on | DEC-002 |
| DEC-004 | supersedes | DEC-003 |
| REQ-004 | depends_on | DEC-004 |

## Out of Scope

- 改變 main 上 Release 的驗證內容或發佈流程本身。
- 加分支保護或 ruleset。

## Open Decisions

- None.

## Routing/Gates

- grilling
- spec-governance

## Revision History

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-12-21 | 草稿：記錄問題、已查證事實與第一個待決定事項。 |
| 3 | 2026-12-21 | Q-001 採用 GitHub App token；新增 REQ-002、REQ-003、DEC-002、AC-002、AC-003；DEC-003 待決定。 |
| 5 | 2026-12-21 | Q-002 採用直接失敗；新增 REQ-004、DEC-004、AC-004、Acceptance Mapping；決定設定文件位置與上線順序。 |
| 6 | 2026-12-21 | Open Decisions 改為標準的 None 標記。 |

## Current Specification

See Problem, Solution, Requirements and Acceptance Criteria above.

## Decision History

See Decisions, Discussion Context and the sourced Discussion History below.

## Pending Discussion

None.

## Completeness Gaps

None.

<!-- spec-audit:start -->
## Discussion History



### Source and Revision Audit

```jsonl
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"25ef12c2f49c9a63dc7ccd986ac11e916974f060a1e2938d818a986b01b608a2","event_type":"start","event_version":1,"open_decisions":["DEC-001：Version PR 用哪種身分建立或觸發檢查。"],"previous_event_hash":null,"previous_snapshot_hash":null,"recorded_at":"2026-12-21T00:57:16.817206+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"verifies","source":"AC-001","target":"REQ-001"}],"revision":1,"snapshot_hash":"b310d08fcaddfc7d9db49ee82847cbed446dba3bc08f2a79fde5a123963fab25","verdict":"BLOCKED","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"8f6cd5b4b6ed993a8c1f18b02a3556dff892a758d79a96ed8d6e6e10bc513376","event_type":"reconcile","event_version":1,"open_decisions":["DEC-001：Version PR 用哪種身分建立或觸發檢查。","Q-001@2"],"previous_event_hash":"25ef12c2f49c9a63dc7ccd986ac11e916974f060a1e2938d818a986b01b608a2","previous_snapshot_hash":"b310d08fcaddfc7d9db49ee82847cbed446dba3bc08f2a79fde5a123963fab25","recorded_at":"2026-12-21T00:57:30.842580+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"verifies","source":"AC-001","target":"REQ-001"}],"revision":2,"snapshot_hash":"0f2de671196aaa4d7b9eebcaf3ce36db6764c5bba447ce0f7124e87c001bd9c9","verdict":"BLOCKED","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":["AC-002","AC-003","DEC-002","DEC-003","DISC-002","REQ-002","REQ-003"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-002","AC-003","DEC-002","DEC-003","DISC-002","REQ-002","REQ-003"],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"43cba2ff354155984458b1960d5d233b1ecacc08dbde9cbcc4d5b89da6a6b566","event_type":"reconcile","event_version":1,"open_decisions":["DEC-003：App 設定不存在或換 token 失敗時，版本工作要怎麼處理。"],"previous_event_hash":"8f6cd5b4b6ed993a8c1f18b02a3556dff892a758d79a96ed8d6e6e10bc513376","previous_snapshot_hash":"0f2de671196aaa4d7b9eebcaf3ce36db6764c5bba447ce0f7124e87c001bd9c9","recorded_at":"2026-12-21T01:00:55.548189+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"}],"revision":3,"snapshot_hash":"044babe062e479ee07173a7538279141619c5d2160621762b200e506848301f3","verdict":"BLOCKED","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"aa69939ff9e309576a339c28d29d128fd53a825927e9dbdbcb6154f629311701","event_type":"reconcile","event_version":1,"open_decisions":["DEC-003：App 設定不存在或換 token 失敗時，版本工作要怎麼處理。","Q-002@4"],"previous_event_hash":"43cba2ff354155984458b1960d5d233b1ecacc08dbde9cbcc4d5b89da6a6b566","previous_snapshot_hash":"044babe062e479ee07173a7538279141619c5d2160621762b200e506848301f3","recorded_at":"2026-12-21T01:01:03.022739+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"}],"revision":4,"snapshot_hash":"2a8bf6da679190407d1811c5f98d22dc5a8c35522affc442776e5d600f236cb5","verdict":"BLOCKED","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":["AC-004","DEC-004","DISC-003","REQ-004"],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":["AC-004","DEC-004","DISC-003","REQ-004"],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"270f75ee862f4efa456527781e6bb29fc74e5b10faec0cc41ca6bf5fda874a51","event_type":"reconcile","event_version":1,"open_decisions":["無。"],"previous_event_hash":"aa69939ff9e309576a339c28d29d128fd53a825927e9dbdbcb6154f629311701","previous_snapshot_hash":"2a8bf6da679190407d1811c5f98d22dc5a8c35522affc442776e5d600f236cb5","recorded_at":"2026-12-21T01:03:43.285770+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"supersedes","source":"DEC-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-004","target":"DEC-004"}],"revision":5,"snapshot_hash":"d3f946e0e2c03c2e318ef8c43e0373c4976be545b1eb852890c9132075eda971","verdict":"BLOCKED","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"acceptance_changes":[],"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"7ae3c3793f8cd8c4bedbe1cdc831822cc4740c56574739c7868109a332060f0d","event_type":"reconcile","event_version":1,"open_decisions":[],"previous_event_hash":"270f75ee862f4efa456527781e6bb29fc74e5b10faec0cc41ca6bf5fda874a51","previous_snapshot_hash":"d3f946e0e2c03c2e318ef8c43e0373c4976be545b1eb852890c9132075eda971","recorded_at":"2026-12-21T01:03:54.983025+00:00","relationships":[{"relation":"depends_on","source":"REQ-001","target":"DEC-001"},{"relation":"supersedes","source":"DEC-002","target":"DEC-001"},{"relation":"depends_on","source":"REQ-002","target":"DEC-002"},{"relation":"depends_on","source":"REQ-003","target":"DEC-002"},{"relation":"supersedes","source":"DEC-004","target":"DEC-003"},{"relation":"depends_on","source":"REQ-004","target":"DEC-004"}],"revision":6,"snapshot_hash":"9ee2e81ef4e2e4216f3461d34e8d8a0f38367fea0e159b40e7376c37b7db8b0b","verdict":"PASS","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
{"affected_ids":[],"conflicts":[],"continuity":"continuous","delta":{"added_ids":[],"changed_ids":[],"removed_ids":[]},"epoch":"c86105b8fff343698354f85bf14489bd","event_hash":"7d2b87aabe4f15e144e782562eaaae304c57c9c438a85560849fbc5307202ebc","event_type":"materialize","event_version":1,"open_decisions":[],"previous_event_hash":"7ae3c3793f8cd8c4bedbe1cdc831822cc4740c56574739c7868109a332060f0d","previous_snapshot_hash":"9ee2e81ef4e2e4216f3461d34e8d8a0f38367fea0e159b40e7376c37b7db8b0b","recorded_at":"2026-12-21T01:04:19.227608+00:00","relationships":[],"revision":6,"snapshot_hash":"254ef0b6b926f505c356da67b68dc87ec59e8747690a3f05f9ecb024621726a1","verdict":"PASS","working_id":"WORKING-SPEC-e7b0ba95b129-version-pr-checks"}
```
<!-- spec-audit:end -->
