# 治理規則對照表：上游同步 0cf239c

來源：合併前 main（`2f20ffb`）中 11 個內容衝突檔案相對上游 `49dd158` 新增的 fork 文字行（去除空白、少於 12 字元與純符號行），共 758 條。

判定：合併後同一檔案仍有完全相同的文字行為「仍存在」；否則為「已處理」並說明。

其餘檔案不需列入：三方合併只有在 fork 也改動同一處時才會更動 fork 新增的文字，而那些地方都會成為衝突。

## 摘要

| 檔案 | 規則數 | 仍存在 | 已處理 |
|---|---|---|---|
| `governed-engineering-skills/.claude-plugin/plugin.json` | 12 | 12 | 0 |
| `governed-engineering-skills/AGENTS.md` | 5 | 5 | 0 |
| `governed-engineering-skills/README.md` | 88 | 88 | 0 |
| `governed-engineering-skills/docs/engineering/code-review.md` | 14 | 14 | 0 |
| `governed-engineering-skills/docs/productivity/grilling.md` | 63 | 63 | 0 |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 336 | 336 | 0 |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 24 | 24 | 0 |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 11 | 10 | 1 |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 107 | 107 | 0 |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 29 | 28 | 1 |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 69 | 69 | 0 |

## 已處理

| 檔案 | main 行號 | 原文 | 處理 |
|---|---|---|---|
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 90 | Side effects happen inline as decisions crystallize — run the `/domain-modeling` skill to keep the domain model current as you go: | 已改為上游寫法：上游 1429e4d 在 grilling 步驟同時載入 domain-modeling，此句的 `/domain-modeling` 提示移到該步驟。 |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 40 | - confirms its clean worktree is based on the integration branch before starting; | 已改為上游寫法並補回「clean」：新句為 confirms its clean worktree is based on the integration branch before starting, and resets onto it if not。 |

## 全部規則

| 檔案 | main 行號 | 狀態 | 原文 |
|---|---|---|---|
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 6 | 仍存在 | ## Engineering discussion entry |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 8 | 仍存在 | For every engineering task, `grilling` owns discussion state from entry, including |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 9 | 仍存在 | read-only diagnosis, explanation and proposal exploration. Start or resume the |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 10 | 仍存在 | same task's canonical working SPEC in `specs/` before a substantive answer. Initial |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 11 | 仍存在 | fact discovery may precede entry; ask only genuine unresolved user decisions. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 12 | 仍存在 | Supporting skills still diagnose, explain and compare alternatives. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 14 | 仍存在 | Use the spec-governance discussion entry contract at |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 15 | 仍存在 | `references/discussion-entry.md` in the resolved spec-governance skill. Save sourced |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 16 | 仍存在 | goals, constraints, facts, answers and candidate suggestions. A candidate is not an |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 17 | 仍存在 | adopted requirement or execution grant; rejected/deferred candidates do not block |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 18 | 仍存在 | the original task. If saving fails, disclose the gap and continue discussion or repair; only dependent product changes wait for synchronization. Pure discussion may finish with a saved working record and no |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 19 | 仍存在 | formal SPEC. Materialize only a complete adopted change scope, expected behavior, |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 20 | 仍存在 | decisions and acceptance criteria. Reopen confirmed changes and create successors |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 21 | 仍存在 | for implemented contracts using the existing lifecycle. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 23 | 仍存在 | Explicitly invoke the discussion owner and router with the actual task, turn and |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 24 | 仍存在 | source references. Save and verify the current discussion before dependent product |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 25 | 仍存在 | operations and before completing the turn. The bundle registers no lifecycle hooks |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 26 | 仍存在 | and requires no host trust, loading or firing evidence. Preserve legacy observations |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 27 | 仍存在 | as history. Permit bounded repair; after failed synchronization, report the unsaved |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 28 | 仍存在 | scope and keep reading, discussion and document repair available. Product changes |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 29 | 仍存在 | still require the current SPEC and valid execution authorization. Reply hashes are |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 30 | 仍存在 | audit evidence; they do not prove semantic completeness or intercept host tools. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 34 | 仍存在 | ## Shared discussion and execution boundary |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 36 | 仍存在 | Apply `references/managed-delivery.md` from the resolved `implement` skill |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 37 | 仍存在 | to all projects and subsequent turns. Keep SPEC reconciliation active while product |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 38 | 仍存在 | execution is paused. Requirement changes and option adoption are not execution |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 39 | 仍存在 | authorization. Observe routing results before dependent tools; never compose a gate |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 40 | 仍存在 | and an unconditional write. Use managed receipts and the managed patch entrypoint |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 41 | 仍存在 | for supported product edits; do not fall back to direct tools on rejection. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 44 | 仍存在 | Interview me relentlessly about every aspect of this until we reach a shared understanding. Walk down each branch of the decision tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 46 | 仍存在 | Before asking, follow the shared Decision Question Contract supplied by `/ask-matt`. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 48 | 仍存在 | Ask the questions one at a time, waiting for feedback on each question before continuing. Asking multiple questions at once is bewildering. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 50 | 仍存在 | Do not implement or perform product, Git, or external actions until I confirm we |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 51 | 仍存在 | have reached a shared understanding. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 53 | 仍存在 | For all engineering work, start or resolve the same canonical working |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 54 | 仍存在 | `specs/SPEC-####-<slug>.md` before the first substantive answer or decision question. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 55 | 仍存在 | After each turn invoke `spec-governance.reconcile` for new adopted content and append sourced |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 56 | 仍存在 | discussion history there. Do not create a separate working document or journal. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 57 | 仍存在 | Persist readable requirements and structured `DISC-###` context before displaying the |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 58 | 仍存在 | Spec delta, affected stable IDs, relationships, conflicts, open decisions, and |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 59 | 仍存在 | `PASS/BLOCKED` consistency result or asking another question. Preserve the visible |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 60 | 仍存在 | user answer and explicitly stated rationale in DISC records, but never store a full |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 61 | 仍存在 | transcript, hidden reasoning or secrets. The journal may retain bounded sourced goals and discussion summaries. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 63 | 仍存在 | If a confirmed unimplemented spec may change, invoke `spec-governance.reopen` before |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 64 | 仍存在 | asking the clarifying question. Preserve its SPEC ID and path. Implemented specs |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 65 | 仍存在 | never reopen. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 67 | 仍存在 | Investigate factual blockers first; ask only an unresolved user decision. When an adopted change contract is decision-complete, |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 68 | 仍存在 | present the complete proposal and intended non-spec diff once. After explicit user |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 69 | 仍存在 | confirmation, invoke `spec-governance.materialize`; confirmation is separate from |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 70 | 仍存在 | the exact `開始執行` execution authorization. Follow spec-governance's consolidated |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 71 | 仍存在 | discussion and delivery policy for relevant history, resumption and lock recovery. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 73 | 仍存在 | ## Preserve active discussion through the final reply |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 75 | 仍存在 | Apply the shared Decision Question Contract's discussion completion loop. Mixed |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 76 | 仍存在 | answer/requirement/question messages retain every component. Reconcile decisions, |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 77 | 仍存在 | reload SPEC context, then present the next saved question in this turn. A factual |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 78 | 仍存在 | side answer reconnects the same unanswered question. Run spec-governance |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 79 | 仍存在 | `finish-turn` and inspect its result before finalizing; a statement that discussion |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 80 | 仍存在 | will continue later is insufficient. A product pause does not pause discussion. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 81 | 仍存在 | Only a presented pending question, an evidenced blocker with required input, an |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 82 | 仍存在 | explicit user discussion pause, or a presented decision-complete proposal permits |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 83 | 仍存在 | waiting. The check grants no product execution authority. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 85 | 仍存在 | Discussion starts in one `specs/SPEC-####-*.md` working file. Each new answer updates that file; confirmation keeps its ID and path. Decisions, pending discussion, completeness gaps and source history remain together. New discussions do not create a parallel WORKING-SPEC/journal pair. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 87 | 仍存在 | ## SPEC update visibility |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 89 | 仍存在 | Every successful SPEC save, including a working revision, must be reported in that |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 90 | 仍存在 | turn with a clickable canonical SPEC ID/title link, actual revision and lifecycle |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 91 | 仍存在 | status, a short change summary and the current execution authorization state. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 92 | 仍存在 | A failed save must be described as failed; never claim that an unpersisted change |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 93 | 仍存在 | was saved. Link the same canonical file through reopening and confirmation. |
| `governed-engineering-skills/skills/productivity/grilling/SKILL.md` | 95 | 仍存在 | Word each decision question so "yes" accepts the recommended answer. Keep the fork's one-question-at-a-time persisted discussion contract. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 4 | 仍存在 | description: Scan an existing codebase for deepening and data-flow opportunities, compare execution cost, real-time feasibility, maintainability, extensibility, and model evidence, present candidates as a visual HTML report, then grill through the selected candidate. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 11 | 仍存在 | Before proposing a target architecture, invoke the `engineering-risk-routing` skill and follow its shared governed entry gate, then route through the `clarify-improvement-proposals` skill and the `govern-modular-event-architecture` skill. For an existing project without supported governance, inventory the as-is architecture and baseline before describing the target. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 15 | 仍存在 | - Run the `/codebase-design` skill for the architecture vocabulary (**module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, **locality**) and its principles (the deletion test, "the interface is the test surface", "one adapter = hypothetical seam, two = real"). Use these terms exactly in every suggestion — don't drift into "component," "service," "API," or "boundary." |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 17 | 仍存在 | - Invoke the `govern-modular-event-architecture` skill and apply its evidence-calibrated Flow cost review, including all four ordered dimensions and fail-closed model-assurance rules, before assigning recommendation strength. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 40 | 仍存在 | For every material candidate, reconstruct the actual as-is Flow before proposing |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 41 | 仍存在 | the target. Trace ordered Module/Port/Event steps, state commits, callbacks, |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 42 | 仍存在 | side effects, errors, execution contexts, data ownership, payload lifetime, and |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 43 | 仍存在 | resource costs. Establish a production-equivalent baseline when execution |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 44 | 仍存在 | evidence can change the recommendation. Do not treat an accepted external |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 45 | 仍存在 | contract as evidence that the internal orchestration is good. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 47 | 仍存在 | Compare at least two structurally different target Flows when the candidate |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 48 | 仍存在 | changes data or control movement. Screen functional admission first, then |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 49 | 仍存在 | execution and real-time constraints, concrete change scenarios, and model |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 50 | 仍存在 | assurance. A local refactor may report Flow impact `N/A` only with a specific |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 51 | 仍存在 | source-backed reason. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 61 | 仍存在 | - **Files** — which files/modules are involved |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 62 | 仍存在 | - **Problem** — why the current architecture is causing friction |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 63 | 仍存在 | - **Solution** — plain English description of what would change |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 64 | 仍存在 | - **Benefits** — explained in terms of locality and leverage, and how tests would improve |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 65 | 仍存在 | - **Before / After diagram** — side-by-side, custom-drawn, illustrating the shallowness and the deepening |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 66 | 仍存在 | - **Flow evidence** — as-is/target sequence, critical path, model verdict, predicted/observed error, scenario coverage, resource headroom, and blocked evidence |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 67 | 仍存在 | - **Evolution evidence** — source/subscriber/adapter/stage/platform change scenarios and their affected interfaces, mappings, tests, and deployment artifacts |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 68 | 仍存在 | - **Candidate tradeoffs** — constraint failures followed by a Pareto comparison; never a universal weighted score |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 69 | 仍存在 | - **Recommendation strength** — one of `Strong`, `Worth exploring`, `Speculative`, rendered as a badge |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 85 | 仍存在 | Do not call an `estimated` model a performance winner. Resolve budgets, |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 86 | 仍存在 | platform/toolchain facts, benchmark triggers, prediction errors, reserves, and |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 87 | 仍存在 | load-bearing scenario gaps before a calibrated or validated claim. Route |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 88 | 仍存在 | required physical/OS evidence through the `validate-on-device` skill. |
| `governed-engineering-skills/skills/engineering/improve-codebase-architecture/SKILL.md` | 90 | 已處理 | Side effects happen inline as decisions crystallize — run the `/domain-modeling` skill to keep the domain model current as you go: |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 7 | 仍存在 | ## Universal SPEC visibility and execution boundary |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 9 | 仍存在 | Apply this workflow to every project, language, size of change and later turn. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 10 | 仍存在 | Before product implementation (including bug fixes, tests, runtime configuration, |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 11 | 仍存在 | source formatting and executable generated output), establish the current confirmed SPEC, present it, and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 12 | 仍存在 | observe the user's exact `開始執行` for that scope. A requirement, option answer, |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 13 | 仍存在 | adoption, small follow-up or prior task authorization is not a new execution grant. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 14 | 仍存在 | Author, revise and save SPECs, proposals, GLOSSARY, ADRs, architecture records and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 15 | 仍存在 | documentation views without waiting for `開始執行`. Document writes grant no product |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 16 | 仍存在 | execution authority. Keep document conflict and path protections active. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 18 | 仍存在 | Every completed SPEC creation or reconfirmed revision must appear in the actual |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 19 | 仍存在 | user-visible reply: **SPEC ID and title linked to the canonical file**, a nonempty |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 20 | 仍存在 | scope summary or revision delta, and the actual authorization state. A saved file, |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 21 | 仍存在 | opened side panel, plain filename or `proposal_presented: true` alone is insufficient. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 22 | 仍存在 | Without authorization, say `SPEC 已完成，等待「開始執行」。`; after current verified |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 23 | 仍存在 | authorization, say `SPEC 已完成，已取得本次「開始執行」授權。` and identify the scope. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 24 | 仍存在 | Do not ask again when the user has already authorized the just-discussed scope. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 26 | 仍存在 | Reload the current working reference and execution status before dependent product |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 27 | 仍存在 | operations. New requirements suspend the previous scope until reconciled and freshly |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 28 | 仍存在 | authorized. Use the managed entrypoint and inspect its result; do not fall back to |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 29 | 仍存在 | direct patch or Shell writes when blocked. No per-project or global AGENTS reminder |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 30 | 仍存在 | is needed. This is a plugin workflow contract, not host interception. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 32 | 仍存在 | ## Shared discussion and execution boundary |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 34 | 仍存在 | Apply the [managed delivery contract](../implement/references/managed-delivery.md) |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 35 | 仍存在 | to all projects and subsequent turns. Keep SPEC reconciliation active while product |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 36 | 仍存在 | execution is paused. Requirement changes and option adoption are not execution |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 37 | 仍存在 | authorization. Observe routing results before dependent tools; never compose a gate |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 38 | 仍存在 | and an unconditional write. Use managed receipts and the managed patch entrypoint |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 39 | 仍存在 | for supported product edits; do not fall back to direct tools on rejection. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 44 | 仍存在 | ## Governed entry gate |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 46 | 仍存在 | Invoke the `engineering-risk-routing` skill and follow its shared governed entry gate before mutation. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 48 | 仍存在 | Resolve the canonical spec through `spec-governance`. Require a `confirmed` spec and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 49 | 仍存在 | a `spec-verified: PASS` result. Before implementation, render a REQ → AC → test-seam |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 50 | 仍存在 | traceability assessment; missing requirements, validation methods, invalid |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 51 | 仍存在 | references, conflicts, or open decisions are `BLOCKED`. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 58 | 仍存在 | Immediately before governed mutation, run `scripts/spec_delivery.py --project-root |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 59 | 仍存在 | <root> --spec <canonical-path> --expected-hash <verified-file-sha256> |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 60 | 仍存在 | --authorization <original-explicit-execution-instruction> --working-reference |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 61 | 仍存在 | <working-id> --task-ref <task-id>`. Require `product_code_allowed: true` and PASS. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 62 | 仍存在 | Record the hash during spec verification, not by replacing a stale hash after an |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 63 | 仍存在 | unreviewed change. Replay the actual user authorization, never synthesize it from |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 64 | 仍存在 | proposal adoption, a numbered answer, silence or mode changes. This CLI checks the |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 65 | 仍存在 | plugin's governed entry point; it is not a host-wide write interceptor. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 67 | 仍存在 | Before handing off to TDD or authoring product source, the delivery workflow invokes |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 68 | 仍存在 | the `formatter-governance` skill with the original ProjectState evidence. Continue only after |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 69 | 仍存在 | its applicable non-mutating formatter gate passes; keep formatter mappings with |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 70 | 仍存在 | their owning skill. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 76 | 仍存在 | After every AC has actual PASS evidence and the code-review Spec axis reports no |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 77 | 仍存在 | missing, incorrect, or scope-creep behavior, the implement orchestration may update |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 78 | 仍存在 | the canonical spec revision to `implemented` and append the evidence. Standalone |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 79 | 仍存在 | code review remains read-only and never performs this lifecycle mutation. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 81 | 仍存在 | Commit only when the user or repository instructions explicitly authorize a commit. Otherwise report the completed diff and validation evidence without committing. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 83 | 仍存在 | ## Project validation obligations |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 85 | 仍存在 | Managed modification admission verifies the current SPEC and valid authorization. Generate `validation/acceptance-SPEC-####.json` from SPEC through the common entry; planning and enablement are checked when their operations require them, not as preconditions for the edits that produce them. Final HIL evidence is not required to perform authorized implementation that produces it. Before reporting overall acceptance, call managed `complete` with phase `acceptance`; release requires a separate `release` assessment. Preserve partial host PASS while missing necessary evidence keeps overall acceptance BLOCKED. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 87 | 仍存在 | ## Test and validation storage governance |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 89 | 仍存在 | Apply [the shared test/validation contract](../govern-modular-event-architecture/references/test-validation-architecture.md). Keep test source and support |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 90 | 仍存在 | in tests/ by Module/Flow ownership, authored validation definitions in validation/, |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 91 | 仍存在 | and generated evidence in unique immutable artifacts/ runs. specs/ only references |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 92 | 仍存在 | fixed runs. Run the whole-project layout gate for positions, roles, owners and references. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 93 | 仍存在 | Language, dependency and isolation checks are outside layout scope; independently |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 94 | 仍存在 | required architecture or device checks retain their own completion requirements. Do not change project Git policy. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 96 | 仍存在 | ## Bounded diagnosis and recovery |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 98 | 仍存在 | Separate discovered skill names, callable CLI capabilities and actual check |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 99 | 仍存在 | verdicts. `test-validation-layout` resolves to the validated `architecture_cli.py |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 100 | 仍存在 | layout` result; a callable FAIL or BLOCKED remains a failed or blocked check. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 101 | 仍存在 | An explicit caller capability limit is never expanded by discovery. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 103 | 仍存在 | A blocker records category, original evidence, affected branch, repair suggestion, |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 104 | 仍存在 | authorization requirement, reproducible recheck, success condition and resume target. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 105 | 仍存在 | Investigate discoverable facts and prepare the concrete repair first. Reuse current |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 106 | 仍存在 | authorization for deterministic repairs within the confirmed contract; ask only |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 107 | 仍存在 | for missing decisions, authority or external conditions. Never change acceptance |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 108 | 仍存在 | thresholds or replace required runtime evidence with host results. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 110 | 仍存在 | Managed `recover` stores branch state beside the existing execution receipt. It |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 111 | 仍存在 | checks the same task/SPEC binding, reserves each attempt before effects, and allows |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 112 | 仍存在 | at most three attempts and 120 seconds per input cycle. Identical failed inputs |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 113 | 仍存在 | require evidenced temporary failure to retry; changed actual inputs or repair |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 114 | 仍存在 | start a new bounded cycle while preserving history. Unsupported rechecks remain |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 115 | 仍存在 | investigation, never success. Existing discussion repair allowances are untouched. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 117 | 仍存在 | ## SPEC update visibility |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 119 | 仍存在 | Every successful SPEC save, including a working revision, must be reported in that |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 120 | 仍存在 | turn with a clickable canonical SPEC ID/title link, actual revision and lifecycle |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 121 | 仍存在 | status, a short change summary and the current execution authorization state. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 122 | 仍存在 | A failed save must be described as failed; never claim that an unpersisted change |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 123 | 仍存在 | was saved. Link the same canonical file through reopening and confirmation. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 125 | 仍存在 | ## Shared implementation and correction path |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 127 | 仍存在 | Follow the common modification entry in `references/managed-delivery.md` and the |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 128 | 仍存在 | consolidated discussion policy in spec-governance. Setup, implementation and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 129 | 仍存在 | same-scope verification repairs use the same current authorization. Missing |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 130 | 仍存在 | results to be produced do not prohibit their implementation; final acceptance |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 131 | 仍存在 | still requires the confirmed layers and evidence. Read `generate-acceptance` |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 132 | 仍存在 | output before applying its derived patch and preserve unresolved planning gaps. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 134 | 仍存在 | ## Production-module verification |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 136 | 仍存在 | For a functional change, list affected production modules, public interfaces and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 137 | 仍存在 | cases mapped to the current ACs before implementation. Execute complete production |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 138 | 仍存在 | modules through those interfaces; verify inputs/outputs, state transitions, event |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 139 | 仍存在 | order and error recovery. Fake or Replay only external dependencies and retain the |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 140 | 仍存在 | module's production algorithms and state machines. Add cross-module integration and |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 141 | 仍存在 | shared Adapter Contract tests where coordination or ports change. Reuse qualifying |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 142 | 仍存在 | existing cases instead of duplicating harnesses. Missing cases or execution evidence |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 143 | 仍存在 | keep functional completion BLOCKED. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 145 | 仍存在 | Use verification-ladder for selected SIL/PIL/HIL/System obligations. Report module |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 146 | 仍存在 | SIL, integration/Adapter Contract, build, Web and AST/architecture separately. |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 148 | 仍存在 | ## Diagnosis repair admission |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 150 | 仍存在 | For new or changed diagnosis fixes, require the spec-governance |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 151 | 仍存在 | [fix comparison](../spec-governance/references/discussion-entry.md#diagnosis-fix-contract-review) |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 152 | 仍存在 | before related tests or source edits. Existing managed admission enforces current |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 153 | 仍存在 | registered comparisons and pending questions. Preserve current valid authorization |
| `governed-engineering-skills/skills/engineering/implement/SKILL.md` | 154 | 仍存在 | for covered repairs and unchanged retries; never infer coverage from a shared goal. |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 7 | 仍存在 | ## Governed entry |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 9 | 仍存在 | Before creating branches, worktrees, tracker changes or product edits, call the |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 10 | 仍存在 | Skill tool separately with "spec-governance", "engineering-risk-routing" and |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 11 | 仍存在 | "formatter-governance". Resolve and verify the canonical spec and use the managed |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 12 | 仍存在 | delivery contract supplied by the delivery parent. |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 13 | 仍存在 | Require the same current execution authority, acceptance mappings and formatter |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 14 | 仍存在 | gate as `implement`. Give each implementer the canonical spec, its assigned scope |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 15 | 仍存在 | and the admission context; a ticket or parent message never bypasses its gates. |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 16 | 仍存在 | If a worktree has the wrong base or contains uncommitted work, investigate and |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 17 | 仍存在 | create a correctly based clean worktree; never discard it by resetting. |
| `governed-engineering-skills/skills/engineering/implement-spec/SKILL.md` | 40 | 已處理 | - confirms its clean worktree is based on the integration branch before starting; |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 11 | 仍存在 | Invoke the `engineering-risk-routing` skill and follow its shared governed entry gate. Report governance checker and runtime-evidence status as prerequisites alongside, but not merged into or used to reorder, the existing Standards and Spec findings. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 13 | 仍存在 | The delivery parent also invokes the `formatter-governance` skill in non-mutating check mode. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 14 | 仍存在 | Report its evidence as a prerequisite; standalone review never authorizes a format |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 15 | 仍存在 | write and does not copy the formatter mapping. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 35 | 仍存在 | 1. The canonical path already resolved by `spec-governance`. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 36 | 仍存在 | 2. A canonical `specs/SPEC-####-<slug>.md` path the user passed. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 37 | 仍存在 | 3. A tracker snapshot's explicit canonical local path. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 38 | 仍存在 | 4. A canonical spec matching the branch, then the unique confirmed spec. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 39 | 仍存在 | 5. Legacy issue/PRD sources only when no canonical spec exists. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 41 | 仍存在 | Never choose the newest of multiple candidates. Report `BLOCKED` and ask once for the |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 42 | 仍存在 | canonical path. The local canonical spec is authoritative over tracker text. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 86 | 仍存在 | The Spec axis must additionally report uncovered REQ IDs, unverified AC IDs, and |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 87 | 仍存在 | scope creep as a `SpecTraceabilityAssessment`. This standalone review is read-only; |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 88 | 仍存在 | it must not change spec status. The enclosing `implement` orchestration performs the |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 89 | 仍存在 | `implemented` transition only after both required evidence and Spec PASS exist. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 106 | 仍存在 | ## Project validation obligations |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 108 | 仍存在 | The Spec axis must verify the project validation plan and shared acceptance assessment. Check reload/continuation preserves project requirements, required AC/layer/scenario coverage and current hashes. Host, build, AST and smoke results cannot discharge HIL claims. Report missing or stale evidence as BLOCKED alongside valid partial host results. Review approval does not substitute for executable completion assessment. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 110 | 仍存在 | ## Test and validation storage governance |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 112 | 仍存在 | Apply [the shared test/validation contract](../govern-modular-event-architecture/references/test-validation-architecture.md). Keep test source and support |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 113 | 仍存在 | in tests/ by Module/Flow ownership, authored validation definitions in validation/, |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 114 | 仍存在 | and generated evidence in unique immutable artifacts/ runs. specs/ only references |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 115 | 仍存在 | fixed runs. Run the whole-project layout gate for positions, roles, owners and references. |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 116 | 仍存在 | Language, dependency and isolation checks are outside layout scope; independently |
| `governed-engineering-skills/skills/engineering/code-review/SKILL.md` | 117 | 仍存在 | required architecture or device checks retain their own completion requirements. Do not change project Git policy. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 3 | 仍存在 | description: Automatically route every software-engineering request, including implementation, modification, debugging, review, code explanation, tests, architecture, and deployment. Model-invoked; users never need to name this skill. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 6 | 仍存在 | ## Engineering discussion entry |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 8 | 仍存在 | For every engineering task, `grilling` owns discussion state from entry, including |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 9 | 仍存在 | read-only diagnosis, explanation and proposal exploration. Start or resume the |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 10 | 仍存在 | same task's canonical working SPEC in `specs/` before a substantive answer. Initial |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 11 | 仍存在 | fact discovery may precede entry; ask only genuine unresolved user decisions. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 12 | 仍存在 | Supporting skills still diagnose, explain and compare alternatives. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 14 | 仍存在 | Use the spec-governance discussion entry contract at |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 15 | 仍存在 | `references/discussion-entry.md` in the resolved spec-governance skill. Save sourced |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 16 | 仍存在 | goals, constraints, facts, answers and candidate suggestions. A candidate is not an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 17 | 仍存在 | adopted requirement or execution grant; rejected/deferred candidates do not block |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 18 | 仍存在 | the original task. If saving fails, disclose the gap and continue discussion or repair; only dependent product changes wait for synchronization. Pure discussion may finish with a saved working record and no |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 19 | 仍存在 | formal SPEC. Materialize only after presenting the complete adopted scope, expected behavior, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 20 | 仍存在 | decisions and acceptance criteria and receiving explicit user confirmation. Follow |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 21 | 仍存在 | spec-governance's consolidated discussion and delivery policy for history, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 22 | 仍存在 | resumption, questions, saving and authorization; do not create another gate. Reopen confirmed changes and create successors |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 23 | 仍存在 | for implemented contracts using the existing lifecycle. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 25 | 仍存在 | Explicitly invoke the discussion owner and router with the actual task, turn and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 26 | 仍存在 | source references. Save and verify the current discussion before dependent product |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 27 | 仍存在 | operations and before completing the turn. The bundle registers no lifecycle hooks |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 28 | 仍存在 | and requires no host trust, loading or firing evidence. Preserve legacy observations |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 29 | 仍存在 | as history. Permit bounded repair; after failed synchronization, report the unsaved |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 30 | 仍存在 | scope and keep reading, discussion and document repair available. Product changes |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 31 | 仍存在 | still require the current SPEC and valid execution authorization. Reply hashes are |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 32 | 仍存在 | audit evidence; they do not prove semantic completeness or intercept host tools. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 36 | 仍存在 | ## Universal SPEC visibility and execution boundary |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 38 | 仍存在 | Apply this workflow to every project, language, size of change and later turn. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 39 | 仍存在 | Before product implementation (including bug fixes, tests, runtime configuration, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 40 | 仍存在 | source formatting and executable generated output), establish the current confirmed SPEC, present it, and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 41 | 仍存在 | observe the user's exact `開始執行` for that scope. A requirement, option answer, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 42 | 仍存在 | adoption, small follow-up or prior task authorization is not a new execution grant. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 43 | 仍存在 | Author, revise and save SPECs, proposals, GLOSSARY, ADRs, architecture records and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 44 | 仍存在 | documentation views without waiting for `開始執行`. Document writes grant no product |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 45 | 仍存在 | execution authority. Keep document conflict and path protections active. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 47 | 仍存在 | Every completed SPEC creation or reconfirmed revision must appear in the actual |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 48 | 仍存在 | user-visible reply: **SPEC ID and title linked to the canonical file**, a nonempty |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 49 | 仍存在 | scope summary or revision delta, and the actual authorization state. A saved file, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 50 | 仍存在 | opened side panel, plain filename or `proposal_presented: true` alone is insufficient. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 51 | 仍存在 | Without authorization, say `SPEC 已完成，等待「開始執行」。`; after current verified |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 52 | 仍存在 | authorization, say `SPEC 已完成，已取得本次「開始執行」授權。` and identify the scope. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 53 | 仍存在 | Do not ask again when the user has already authorized the just-discussed scope. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 55 | 仍存在 | Reload the current working reference and execution status before dependent product |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 56 | 仍存在 | operations. New requirements suspend the previous scope until reconciled and freshly |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 57 | 仍存在 | authorized. Use the managed entrypoint and inspect its result; do not fall back to |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 58 | 仍存在 | direct patch or Shell writes when blocked. No per-project or global AGENTS reminder |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 59 | 仍存在 | is needed. This is a plugin workflow contract, not host interception. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 61 | 仍存在 | ## Shared discussion and execution boundary |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 63 | 仍存在 | Apply the [managed delivery contract](../implement/references/managed-delivery.md) |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 64 | 仍存在 | to all projects and subsequent turns. Keep SPEC reconciliation active while product |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 65 | 仍存在 | execution is paused. Requirement changes and option adoption are not execution |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 66 | 仍存在 | authorization. Observe routing results before dependent tools; never compose a gate |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 67 | 仍存在 | and an unconditional write. Use managed receipts and the managed patch entrypoint |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 68 | 仍存在 | for supported product edits; do not fall back to direct tools on rejection. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 71 | 仍存在 | # Automatic Engineering Router |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 73 | 仍存在 | Use this skill automatically whenever the user's intent is software engineering. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 74 | 仍存在 | The user describes the work; never require them to know or invoke `ask-matt`. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 75 | 仍存在 | Standalone notes and non-engineering writing remain outside this router. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 77 | 仍存在 | Before any governed engineering workflow asks the user to choose a design or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 78 | 仍存在 | specification outcome, read and enforce |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 79 | 仍存在 | [the shared Decision Question Contract](references/decision-question-contract.md). |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 80 | 仍存在 | The contract applies to explicit downstream skills as well as inferred routes. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 81 | 仍存在 | Before any question surface, run spec-governance question-policy with current host |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 82 | 仍存在 | instructions and saved question context. Default must not invoke menu tools; use |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 83 | 仍存在 | permitted numbered text or one persisted open text question. Only already-active |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 84 | 仍存在 | Plan may use a permitted menu. Apply the same policy to retries and alternatives. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 86 | 仍存在 | ## Ordered route |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 88 | 仍存在 | Use this fixed precedence: |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 91 | 仍存在 | explicit skill |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 92 | 仍存在 | → ordered hard intent |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 93 | 仍存在 | → three-state ProjectState |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 94 | 仍存在 | → active SpecContext |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 95 | 仍存在 | → R0–R3 required gates |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 96 | 仍存在 | → capability check |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 97 | 仍存在 | → authoritative handoff |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 100 | 仍存在 | 1. Read the repository and task context without mutation. Discover Git and filesystem |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 101 | 仍存在 | facts instead of asking the user. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 102 | 仍存在 | 2. Run `scripts/guided_workflow_router.py` from the |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 103 | 仍存在 | `engineering-risk-routing` skill, or apply its contracts exactly when the runtime |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 104 | 仍存在 | cannot execute the script. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 105 | 仍存在 | 3. Treat `GuidedRouteDecision.selected_skill` as authoritative. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 106 | 仍存在 | `RoutingDecision.next_skill` is only a risk advisory. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 107 | 仍存在 | 4. Hand off to the selected skill automatically. Do not ask the user to invoke it. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 108 | 仍存在 | 5. Stop on `BLOCKED`. Continue transparently on `DEGRADED` only when the decision |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 109 | 仍存在 | names an equivalent primitive. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 111 | 仍存在 | ## Turn-boundary rerouting |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 113 | 仍存在 | On every turn, call the router with the current task's `--task-ref`, actual |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 114 | 仍存在 | `--turn-ref` and `--source-ref`, and, once |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 115 | 仍存在 | resolved, `--working-reference`. The router reloads the persisted canonical working SPEC; |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 116 | 仍存在 | do not rely on a remembered `has_unresolved_decision` boolean. Never select a |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 117 | 仍存在 | different task's spec to make a route pass. Use `--turn-kind read-only` for a |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 118 | 仍存在 | factual follow-up, `decision-answer` for an explicit answer, and `change-request` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 119 | 仍存在 | for a semantic modification not recognized by the keyword hints. Missing or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 120 | 仍存在 | ambiguous context blocks dependent modification and must be recovered. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 122 | 仍存在 | Pending questions route through spec-governance even when the latest input is |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 123 | 仍存在 | empty, numeric, a mode change, or `開始執行`. A read-only follow-up can proceed while |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 124 | 仍存在 | preserving that pending state. Changes to Git tracking and configuration are |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 125 | 仍存在 | modifying work. After an answer, reconcile against the saved question ID/version |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 126 | 仍存在 | and working revision/hash before rerouting; do not clear pending state yourself. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 128 | 仍存在 | Before governed delivery, run the `implement/scripts/spec_delivery.py` admission |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 129 | 仍存在 | CLI with the resolved canonical path, hash captured at verification, original |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 130 | 仍存在 | explicit execution instruction, working reference and task reference. It reloads |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 131 | 仍存在 | the actual spec and rejects stale, invalid, pending or mismatched state. Neither |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 132 | 仍存在 | an old `spec-verified` label nor proposal adoption replaces this check. This is |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 133 | 仍存在 | a plugin workflow boundary, not interception of arbitrary tool calls. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 135 | 仍存在 | Reassess every user turn through the authoritative router. A short reply such as a |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 136 | 仍存在 | numbered choice inherits a pending governed decision; do not classify it in |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 137 | 仍存在 | isolation and let the previously active skill retain control. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 139 | 仍存在 | Set `has_unresolved_decision=true` if and only if an unresolved user decision is not |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 140 | 仍存在 | discoverable from repository facts and affects the change set's implementation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 141 | 仍存在 | behavior, interface, persistent parameter, failure policy, specification scope, or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 142 | 仍存在 | acceptance threshold. Set it before the first such question, preserve it for short |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 143 | 仍存在 | or numeric answers through reconciliation, and clear it only when |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 144 | 仍存在 | `spec-governance.reconcile` reports no open decisions. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 146 | 仍存在 | Before any active skill presents such a repository-modifying question, rerun the router with |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 147 | 仍存在 | `has_unresolved_decision=true` (CLI `--unresolved-decision`). Do this before showing |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 148 | 仍存在 | the options, not after the user answers. When |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 149 | 仍存在 | `GuidedRouteDecision.selected_skill=grilling`, the active skill stops leading and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 150 | 仍存在 | hands off automatically. The route must name `spec-governance` as the immediate |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 151 | 仍存在 | resume target. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 153 | 仍存在 | Keep factual, read-only follow-ups in their supporting diagnosis, review, or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 154 | 仍存在 | code-understanding flow while grilling retains discussion ownership. Once `grilling` owns a change set, start or resolve its |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 155 | 仍存在 | persistent canonical working SPEC and reconcile every answer through |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 156 | 仍存在 | `spec-governance.reconcile` before asking the next decision. Return to the recorded |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 157 | 仍存在 | supporting or proposal workflow only after the interview is decision-complete and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 158 | 仍存在 | the confirmed canonical spec has materialized. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 160 | 仍存在 | ## ProjectState |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 162 | 仍存在 | Assess both axes independently as `present`, `absent`, or `indeterminate`: |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 164 | 仍存在 | - `implementation`: product source or tests provide strong implementation evidence. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 165 | 仍存在 | - `stateful_context`: formal context such as `GLOSSARY.md`, a spec, PRD, ADR, or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 166 | 仍存在 | architecture manifest provides durable project knowledge. Empty formal-context |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 167 | 仍存在 | files are `indeterminate`, not present. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 169 | 仍存在 | Scan tracked files and non-ignored untracked files. Exclude Git metadata, ignored |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 170 | 仍存在 | dependencies, caches, build output, and generated artifacts. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 172 | 仍存在 | Route modifying work as follows: |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 174 | 仍存在 | - `absent / absent` → `grill-me` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 175 | 仍存在 | - implementation absent and stateful context present → `grill-with-docs` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 176 | 仍存在 | - implementation present → intent-specific exploration, then `grilling` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 177 | 仍存在 | - either axis indeterminate → show the evidence and use `grilling` to ask exactly one |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 178 | 仍存在 | conclusion-changing question; never guess |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 180 | 仍存在 | A resolved confirmed specification proves durable context, not that the current |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 181 | 仍存在 | request continues the same change set. New or specification-changing work still |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 182 | 仍存在 | follows the ProjectState interview route. In a fresh task, exact `開始執行`, optionally |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 183 | 仍存在 | followed by one explicit `specs/SPEC-####-<slug>.md` path, is |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 184 | 仍存在 | `resume_confirmed_spec=true` evidence. Select the sole valid confirmed candidate or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 185 | 仍存在 | the explicit path; ask one selection question when several confirmed candidates |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 186 | 仍存在 | remain, and fail closed when none exists. Quoted, negated, or longer conversational |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 187 | 仍存在 | uses of the phrase are not resume evidence. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 189 | 仍存在 | A README, template, empty scaffold, or empty formal-context file alone is not proof |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 190 | 仍存在 | of a codebase or durable project knowledge. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 192 | 仍存在 | ## Change-set interview contract |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 194 | 仍存在 | Every repository-modifying change set completes grilling before product mutation, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 195 | 仍存在 | regardless of size or an explicitly requested skill such as `tdd`. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 197 | 仍存在 | - Interview the whole change set once. Source, tests, docs, migrations, generated |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 198 | 仍存在 | views, versions, and changelog entries required by that change do not restart it. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 199 | 仍存在 | - A bug may complete read-only diagnosis first. Choosing the fix then requires |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 201 | 仍存在 | - Ask one decision question at a time under the shared Decision Question Contract. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 202 | 仍存在 | - Do not ask discoverable facts. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 203 | 仍存在 | - Before the first substantive engineering answer, start or resolve the same canonical working file |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 204 | 仍存在 | `specs/SPEC-####-<slug>.md`, including its embedded discussion history. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 205 | 仍存在 | Persist every answered decision and its structured `DISC-###` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 206 | 仍存在 | context before another question. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 207 | 仍存在 | - Invoke `spec-governance.reconcile` after every answer and display its Spec delta, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 208 | 仍存在 | affected IDs, relations, conflicts, open decisions, and verdict. Missing journal |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 209 | 仍存在 | continuity is explicit and never reopens already settled decisions by itself. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 210 | 仍存在 | - When an adopted change contract is decision-complete, invoke `spec-governance.materialize` to confirm |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 211 | 仍存在 | that same canonical `specs/SPEC-####-<slug>.md` in place. This spec-only lifecycle write does not |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 212 | 仍存在 | authorize product changes. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 213 | 仍存在 | - Do not modify product source, tests, runtime configuration, executable generated |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 214 | 仍存在 | outputs, Git, or external state until the user |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 215 | 仍存在 | says exact `開始執行`. Every modifying path must complete `spec-verified` before |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 216 | 仍存在 | TDD or implementation. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 217 | 仍存在 | - Enforce this boundary from the plugin's bundled contracts. Never require, create, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 218 | 仍存在 | edit, or depend on a user-global `AGENTS.md` to make spec governance work. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 219 | 仍存在 | - On a later task, resolve and verify a confirmed spec only with the exact fresh-task |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 220 | 仍存在 | phrase or equivalent caller-supplied `resume_confirmed_spec` evidence. Resume its TDD/implementation target without |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 221 | 仍存在 | repeating grilling when there is no new decision or conflict. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 222 | 仍存在 | - If execution exposes any possible contract-changing discretionary decision, invoke |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 223 | 仍存在 | `spec-governance.reopen` before clarification, suspend the existing execution |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 224 | 仍存在 | authorization, and return to grilling one question at a time. Every SPEC revision, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 225 | 仍存在 | including reconfirmation with no actual contract delta, requires a fresh exact |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 226 | 仍存在 | `開始執行` covering that revision. Compiler errors and test failures that can be investigated are |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 227 | 仍存在 | facts, not user decisions. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 228 | 仍存在 | - After spec verification, the delivery parent invokes the `formatter-governance` skill |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 229 | 仍存在 | before handing modifying work to TDD or implementation. Preserve its original |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 230 | 仍存在 | ProjectState evidence and stop on a formatter `BLOCKED` verdict. When the verified |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 231 | 仍存在 | canonical SPEC triggers full-program formatting, let that skill ask once for |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 232 | 仍存在 | write authorization, protect the clean product-and-test scope, prefer a |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 233 | 仍存在 | repository CLI with governed fallback, and keep installation permission plus CLI |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 234 | 仍存在 | write/check evidence inside the same formatter gate. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 236 | 仍存在 | Before commit, invoke `spec-governance.prepare-commit`. Staged or tracked local |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 237 | 仍存在 | working state blocks commit. Ask whether to delete the bundle, keep it local, or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 238 | 仍存在 | archive its normalized journal under `specs/history/`; never perform that disposition |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 239 | 仍存在 | or Git action implicitly. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 241 | 仍存在 | Resolve active specs by explicit path, tracker canonical path, branch match, then the |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 242 | 仍存在 | unique confirmed spec. Multiple candidates are `BLOCKED`; never select the newest. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 243 | 仍存在 | Implemented specs are not active fallback. Resolution alone never supplies resume |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 246 | 仍存在 | ## Wayfinder escalation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 248 | 仍存在 | After grilling, recommend `wayfinder` only when all three signals exist: |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 250 | 仍存在 | 1. at least two decision-ticket candidates; |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 251 | 仍存在 | 2. at least one blocking dependency; |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 252 | 仍存在 | 3. at least one fog area that cannot yet be phrased as a precise ticket. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 254 | 仍存在 | Missing `wayfinder` or tracker capability is `BLOCKED`. Creating a map or tickets is |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 255 | 仍存在 | an external write and still requires `開始執行`. Wayfinder hands off to `to-spec`, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 256 | 仍存在 | then `to-tickets`; it never jumps directly to implementation for a large effort. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 258 | 仍存在 | ## Capability and presentation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 260 | 仍存在 | - Missing `grill-me` with `grilling` available → `DEGRADED`; use the primitive |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 261 | 仍存在 | transparently. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 262 | 仍存在 | - Missing `ask-matt` from a fresh-task inventory → plugin discovery/release failure. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 263 | 仍存在 | - Missing a required non-substitutable skill → `BLOCKED`. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 264 | 仍存在 | - A normal `PASS` route gets one concise summary line. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 265 | 仍存在 | - Expand project, intent, risk, and capability evidence for `DEGRADED`, `BLOCKED`, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 266 | 仍存在 | or any `indeterminate` assessment. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 268 | 仍存在 | ## Preserve active discussion through the final reply |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 270 | 仍存在 | Apply the shared Decision Question Contract's discussion completion loop. Mixed |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 271 | 仍存在 | answer/requirement/question messages retain every component. Reconcile decisions, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 272 | 仍存在 | reload SPEC context, then present the next saved question in this turn. A factual |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 273 | 仍存在 | side answer reconnects the same unanswered question. Run spec-governance |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 274 | 仍存在 | `finish-turn` and inspect its result before finalizing; a statement that discussion |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 275 | 仍存在 | will continue later is insufficient. A product pause does not pause discussion. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 276 | 仍存在 | Only a presented pending question, an evidenced blocker with required input, an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 277 | 仍存在 | explicit user discussion pause, or a presented decision-complete proposal permits |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 278 | 仍存在 | waiting. The check grants no product execution authority. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 280 | 仍存在 | ## Project validation obligations |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 282 | 仍存在 | At entry, resume, and explicit skill reload, run the guided router with current task/SPEC references. Inspect `project_validation`: it rereads project policy, manifest, matrix and device profile with hashes. Preserve its additive `required_gates` on short prompts. A reload is not complete merely because SKILL.md was read. Missing mappings remain BLOCKED for dependent acceptance; continue read-only discovery and spec repair. Unchanged reload does not create a new execution-authorization requirement. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 284 | 仍存在 | ## Test and validation storage governance |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 286 | 仍存在 | Project validation reads large canonical SPECs through the verification-ladder |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 287 | 仍存在 | SPEC reader, preserving full raw hashes and owner history checks. Finite validation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 288 | 仍存在 | JSON/YAML inputs use the documented decimal 5 MB limit; do not apply that limit to |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 289 | 仍存在 | SPEC history or change unrelated capture/patch quotas. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 291 | 仍存在 | Apply [the shared test/validation contract](../govern-modular-event-architecture/references/test-validation-architecture.md). Keep test source and support |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 292 | 仍存在 | in tests/ by Module/Flow ownership, authored validation definitions in validation/, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 293 | 仍存在 | and generated evidence in unique immutable artifacts/ runs. specs/ only references |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 294 | 仍存在 | fixed runs. Run the whole-project layout gate for positions, roles, owners and references. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 295 | 仍存在 | Language, dependency and isolation checks are outside layout scope; independently |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 296 | 仍存在 | required architecture or device checks retain their own completion requirements. Do not change project Git policy. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 298 | 仍存在 | ## Bounded diagnosis and recovery |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 300 | 仍存在 | Separate discovered skill names, callable CLI capabilities and actual check |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 301 | 仍存在 | verdicts. `test-validation-layout` resolves to the validated `architecture_cli.py |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 302 | 仍存在 | layout` result; a callable FAIL or BLOCKED remains a failed or blocked check. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 303 | 仍存在 | An explicit caller capability limit is never expanded by discovery. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 305 | 仍存在 | A blocker records category, original evidence, affected branch, repair suggestion, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 306 | 仍存在 | authorization requirement, reproducible recheck, success condition and resume target. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 307 | 仍存在 | Investigate discoverable facts and prepare the concrete repair first. Reuse current |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 308 | 仍存在 | authorization for deterministic repairs within the confirmed contract; ask only |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 309 | 仍存在 | for missing decisions, authority or external conditions. Never change acceptance |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 310 | 仍存在 | thresholds or replace required runtime evidence with host results. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 312 | 仍存在 | Managed `recover` stores branch state beside the existing execution receipt. It |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 313 | 仍存在 | checks the same task/SPEC binding, reserves each attempt before effects, and allows |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 314 | 仍存在 | at most three attempts and 120 seconds per input cycle. Identical failed inputs |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 315 | 仍存在 | require evidenced temporary failure to retry; changed actual inputs or repair |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 316 | 仍存在 | start a new bounded cycle while preserving history. Unsupported rechecks remain |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 317 | 仍存在 | investigation, never success. Discussion repair uses SPEC-0032 input-state deduplication; historical failure never bars saving or rechecking. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 319 | 仍存在 | ## SPEC update visibility |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 321 | 仍存在 | Every successful SPEC save, including a working revision, must be reported in that |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 322 | 仍存在 | turn with a clickable canonical SPEC ID/title link, actual revision and lifecycle |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 323 | 仍存在 | status, a short change summary and the current execution authorization state. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 324 | 仍存在 | A failed save must be described as failed; never claim that an unpersisted change |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 325 | 仍存在 | was saved. Link the same canonical file through reopening and confirmation. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 327 | 仍存在 | ## Persistent discussion and pre-receipt repair |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 329 | 仍存在 | Resolve the task's explicitly selected project root through the spec owner's binding |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 330 | 仍存在 | before router or owner work. Every new engineering turn reviews its sources |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 331 | 仍存在 | and identified items through `observe`, then records actual contract row mappings |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 332 | 仍存在 | in the same working SPEC; a summary alone is insufficient. Confirmation is explicit, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 333 | 仍存在 | not a side effect of saving discussion. Follow the spec-governance discussion entry |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 334 | 仍存在 | contract for explicit owner recovery and preserved historical observations. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 336 | 仍存在 | Delivery retains valid pending authorization separately from a receipt. Route a |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 337 | 仍存在 | missing acceptance mapping through `plan-acceptance-repair` / `repair-acceptance` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 338 | 仍存在 | in the managed delivery contract; unknown mappings stay as durable drafts. Full |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 339 | 仍存在 | admission still controls product operations, and regular recovery keeps its receipt |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 340 | 仍存在 | requirement. Current discussion verification uses the explicit owner protocol. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 342 | 仍存在 | For other missing validation definitions, use `prepare-validation` with the same |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 343 | 仍存在 | retained authorization. Use `enablement-status` to admit the declared preparation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 344 | 仍存在 | checks before requiring their evidence. Follow the managed delivery continuation |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 345 | 仍存在 | contract through preparation, implementation and final validation. Do not return |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 346 | 仍存在 | control merely on a repairable configuration gap or request the same permission |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 347 | 仍存在 | again. Preserve required evidence and report only genuine unresolved decisions, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 348 | 仍存在 | unavailable external conditions or failures that bounded recovery cannot repair. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 350 | 仍存在 | The workflow remains discussion → specification confirmation → execution authorization → implementation → verification → completion. Save every discussion turn in the same canonical SPEC; an unchanged turn does not increment its revision. A complete sourced review prepares the proposal; the user explicitly confirms the adopted contract in place before execution authorization is considered. Confirmation does not grant execution authority. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 353 | 仍存在 | ## Version compatibility before continuing (SPEC-0035) |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 355 | 仍存在 | On resume or reload, inspect the router's `compatibility` report before dependent |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 356 | 仍存在 | operations. The loaded rules/manifest digest, supported state format, SPEC contract |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 357 | 仍存在 | history, retained authority and validation input hashes key the owner's cache. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 358 | 仍存在 | Changed inputs or a missing/corrupt record trigger a full inventory; only an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 359 | 仍存在 | unchanged verified record may be reused. Present the version, inventory and next |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 360 | 仍存在 | action when a full scan runs. Do not treat a version label or cached PASS as an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 361 | 仍存在 | execution receipt or as acceptance evidence. Existing admission always reruns. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 363 | 仍存在 | The managed `compatibility` operation takes the usual task, spec and working |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 364 | 仍存在 | reference and never grants product authority. It can run while execution is |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 365 | 仍存在 | blocked; unknown history keeps diagnosis and specification saving available. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 366 | 仍存在 | A legacy receipt without `journal_tip` can be read compatibly only when the owner |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 367 | 仍存在 | reconstructs its original document bytes and matches BOTH old file hashes, then |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 368 | 仍存在 | proves the suffix consists solely of unchanged-snapshot discussion events. Preserve |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 369 | 仍存在 | the original receipt/source. Matching revision or snapshot alone is insufficient; |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 370 | 仍存在 | unknown historical serializers, tampering, changed contracts and revocation never |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 371 | 仍存在 | become permission. A stale older application must not invalidate a separately |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 372 | 仍存在 | verified current application, and must never itself be reused. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 374 | 仍存在 | For a deterministic same-scope gap, use the existing acceptance planner and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 375 | 仍存在 | `repair-acceptance`, or reviewed additive `prepare-validation`, preserve original |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 376 | 仍存在 | inputs/hashes and recovery evidence, then replan and retry the original grant. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 377 | 仍存在 | Do this automatically within the retained scope; do not ask for the same grant |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 378 | 仍存在 | again. The compatibility inventory does not infer arbitrary missing settings, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 379 | 仍存在 | reduce thresholds, select an ambiguous SPEC or approve firmware/device actions. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 380 | 仍存在 | If equivalence cannot be established, report the concrete gap and return to |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 381 | 仍存在 | investigation/discussion. Keep rejection evidence and never overwrite concurrent |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 382 | 仍存在 | changes, clear receipts, or fabricate a successful validation. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 384 | 仍存在 | Before handing a newly confirmed plan to delivery, use spec-governance acceptance-plan completeness. Keep draft saving and current authorized repairs available; never confuse generated definitions with planning or acceptance PASS. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 386 | 仍存在 | ## Existing project glossary compatibility |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 388 | 仍存在 | Prefer `GLOSSARY.md` and `GLOSSARY-MAP.md`. If only legacy `CONTEXT.md` or |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 389 | 仍存在 | `CONTEXT-MAP.md` exists, read it before creating a glossary, preserve its content, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 390 | 仍存在 | and use the existing governed document-update workflow for an authorized rename. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 391 | 仍存在 | Do not silently create a second glossary or rename project files during discovery. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 393 | 仍存在 | ## Updated upstream routes |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 395 | 仍存在 | Read a skill's `SKILL.md` before describing its behavior or recommending that one |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 396 | 仍存在 | of its steps be skipped; the summaries here are orientation only. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 398 | 仍存在 | After canonical-spec verification and current delivery admission, use `implement` |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 399 | 仍存在 | for one ticket or explicit `implement-spec` for a whole ticket graph on one |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 400 | 仍存在 | integration branch. Both retain the fork's governance gates. `pr` provides the PR |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 401 | 仍存在 | body format; it does not itself authorize publication. After the fix or build, |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 402 | 仍存在 | recommend user-invoked `retro` in the same session to improve the agent environment. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 403 | 仍存在 | For a missing test seam, propose `improve-codebase-architecture` separately. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 405 | 仍存在 | `wizard` creates a human-operated procedure for provisioning or a migration; |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 406 | 仍存在 | `to-questionnaire` gathers another person's decisions; `wait-what` rephrases an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 407 | 仍存在 | unclear answer; `writing-for-agents` is the writing reference for skills and |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 408 | 仍存在 | agent-facing documents. These add focused capabilities, not alternate execution |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 409 | 仍存在 | permission. The fork retains `resolving-merge-conflicts` for governed merge work. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 411 | 仍存在 | At a phase boundary, read [PHASE-BOUNDARIES.md](PHASE-BOUNDARIES.md) before choosing |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 412 | 仍存在 | continue, clear, a portable handoff, a subagent or compact. Preserve the canonical |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 413 | 仍存在 | SPEC and current task binding across whichever transition is appropriate. |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 415 | 仍存在 | ## Review new diagnosis fixes before continuing |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 417 | 仍存在 | When diagnosis discovers a new or changed repair, invoke spec-governance's |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 418 | 仍存在 | [fix contract review](../spec-governance/references/discussion-entry.md#diagnosis-fix-contract-review) |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 419 | 仍存在 | before tests or product edits. Require registration and all six behavior dimensions |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 420 | 仍存在 | with specific REQ/DEC/AC clauses. A common goal or unchanged SPEC hash is not |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 421 | 仍存在 | semantic coverage. Route changed/unknown behavior back to grilling; preserve an |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 422 | 仍存在 | existing valid receipt for covered repairs. Factual follow-ups never clear pending |
| `governed-engineering-skills/skills/engineering/ask-matt/SKILL.md` | 423 | 仍存在 | questions. Ordinary test retries with the same fix need no new interview. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 1 | 仍存在 | Availability: |
| `governed-engineering-skills/docs/productivity/grilling.md` | 3 | 仍存在 | Install **Governed Engineering Skills** in Codex from the personal Git Marketplace or in Claude Code as the `mattpocock-skills` plugin, then start a new Codex task or Claude Code session. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 5 | 仍存在 | [Source](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) |
| `governed-engineering-skills/docs/productivity/grilling.md` | 9 | 仍存在 | `grilling` is the relentless interview that stress-tests a plan or design before you build it. It walks down the decision tree branch by branch, resolving the dependencies between decisions one at a time until you and the agent share the same understanding. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 11 | 仍存在 | It asks **one question at a time** and waits for your answer before the next — never a bulk list, which is bewildering. Each question comes with the agent's own recommended answer, and any question the codebase can settle it explores instead of asking you. It won't start enacting the plan until you confirm the shared understanding has been reached. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 15 | 仍存在 | Type `/grilling`, or the agent reaches for it automatically when a task fits — this is the underlying primitive, not a user-only entry point. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 17 | 仍存在 | Reach for it when a plan or design still has soft spots and you want them surfaced before code is written. In practice you usually invoke it through one of its two wrappers rather than by name: for a plain grilling session use [grill-me](https://aihero.dev/skills-grill-me); to have the session also write ADRs and a glossary as it goes, use [grill-with-docs](https://aihero.dev/skills-grill-with-docs). |
| `governed-engineering-skills/docs/productivity/grilling.md` | 19 | 仍存在 | ## The decision tree |
| `governed-engineering-skills/docs/productivity/grilling.md` | 21 | 仍存在 | The mental model is a **decision tree**: every plan branches into decisions, and decisions depend on each other. `grilling` descends that tree one node at a time, so an early answer can reshape which questions come next. That is why the questions arrive singly and in dependency order — a firehose of parallel questions loses the structure that makes the interview converge on a shared understanding. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 23 | 仍存在 | ## Pulled out on purpose |
| `governed-engineering-skills/docs/productivity/grilling.md` | 25 | 仍存在 | `grilling` is the **single source of truth** for the interview technique, split out as a model-invoked **primitive** so every skill that needs an interview can reach it instead of reinventing one. [grill-me](https://aihero.dev/skills-grill-me) and [grill-with-docs](https://aihero.dev/skills-grill-with-docs) are model-invoked wrappers selected by the engineering router, while [improve-codebase-architecture](https://aihero.dev/skills-improve-codebase-architecture) and [triage](https://aihero.dev/skills-triage) can also use the same questioning discipline. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 27 | 仍存在 | Keeping the technique in one place means you can also reach for it directly when you just want the interview — without the ADR-writing or ticket-shaping that its wrappers add on top. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 31 | 仍存在 | `grilling` is the interview **primitive** under the main build chain: [grill-with-docs](https://aihero.dev/skills-grill-with-docs) runs it to sharpen context before [to-spec](https://aihero.dev/skills-to-spec) writes the spec. When you're unsure which entry point fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 33 | 仍存在 | ## Discussion remains active while execution is paused |
| `governed-engineering-skills/docs/productivity/grilling.md` | 35 | 仍存在 | Across new and existing projects, accepting a requirement updates the current SPEC |
| `governed-engineering-skills/docs/productivity/grilling.md` | 36 | 仍存在 | before implementation. A pause stops product work while later decisions continue |
| `governed-engineering-skills/docs/productivity/grilling.md` | 37 | 仍存在 | to be recorded. Routing success never grants write permission. Managed delivery |
| `governed-engineering-skills/docs/productivity/grilling.md` | 38 | 仍存在 | binds explicit execution evidence to the current project, task and specification, |
| `governed-engineering-skills/docs/productivity/grilling.md` | 39 | 仍存在 | and checks it inside each supported file replacement. Direct host tools remain |
| `governed-engineering-skills/docs/productivity/grilling.md` | 40 | 仍存在 | outside that boundary; real assistant traces are required in addition to unit tests. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 42 | 仍存在 | See the [managed delivery contract](https://github.com/ShinWeiPeng/skills/blob/main/skills/engineering/implement/references/managed-delivery.md) |
| `governed-engineering-skills/docs/productivity/grilling.md` | 43 | 仍存在 | for request examples, supported operations and evidence limits. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 45 | 仍存在 | ## Keep discussion moving |
| `governed-engineering-skills/docs/productivity/grilling.md` | 47 | 仍存在 | An answer can also contain a scope correction and a technical question. The |
| `governed-engineering-skills/docs/productivity/grilling.md` | 48 | 仍存在 | workflow handles all three, saves decisions to SPEC, and presents the next |
| `governed-engineering-skills/docs/productivity/grilling.md` | 49 | 仍存在 | unresolved question in the same turn. Pure factual follow-ups return to the saved |
| `governed-engineering-skills/docs/productivity/grilling.md` | 50 | 仍存在 | unanswered choice. Waiting requires a presented question, a concrete blocker, |
| `governed-engineering-skills/docs/productivity/grilling.md` | 51 | 仍存在 | your request to pause discussion, or a complete proposal awaiting authorization. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 52 | 仍存在 | The completion check uses existing SPEC state and observed presentation evidence; |
| `governed-engineering-skills/docs/productivity/grilling.md` | 53 | 仍存在 | it does not control the app's final-response behavior or grant execution permission. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 55 | 仍存在 | ## Discussion is saved from entry |
| `governed-engineering-skills/docs/productivity/grilling.md` | 57 | 仍存在 | Engineering work automatically starts or resumes a task-specific working record, |
| `governed-engineering-skills/docs/productivity/grilling.md` | 58 | 仍存在 | including diagnosis and code explanation. Grilling manages that discussion while |
| `governed-engineering-skills/docs/productivity/grilling.md` | 59 | 仍存在 | specialist skills provide facts. Questions are reserved for decisions the user |
| `governed-engineering-skills/docs/productivity/grilling.md` | 60 | 仍存在 | must make. A saved explanation does not need a formal SPEC; an adopted change with |
| `governed-engineering-skills/docs/productivity/grilling.md` | 61 | 仍存在 | complete scope and acceptance does. Suggested changes remain candidates until |
| `governed-engineering-skills/docs/productivity/grilling.md` | 62 | 仍存在 | accepted and do not expand authorization. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 64 | 仍存在 | The router and discussion owner are called explicitly with task and turn sources. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 65 | 仍存在 | No lifecycle hooks are registered, and host trust, loading or firing evidence is |
| `governed-engineering-skills/docs/productivity/grilling.md` | 66 | 仍存在 | not required. Failed saving reports the unsaved scope while discussion and document |
| `governed-engineering-skills/docs/productivity/grilling.md` | 67 | 仍存在 | repair remain available. Product changes require the current SPEC and execution |
| `governed-engineering-skills/docs/productivity/grilling.md` | 68 | 仍存在 | authorization. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 70 | 仍存在 | Discussion starts in one `specs/SPEC-####-*.md` working file. Each new answer updates that file; confirmation keeps its ID and path. Decisions, pending discussion, completeness gaps and source history remain together. New discussions do not create a parallel WORKING-SPEC/journal pair. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 72 | 仍存在 | ## Visible specification updates |
| `governed-engineering-skills/docs/productivity/grilling.md` | 74 | 仍存在 | Each saved working or confirmed SPEC update includes a clickable canonical link, |
| `governed-engineering-skills/docs/productivity/grilling.md` | 75 | 仍存在 | revision, status, change summary and execution authorization state in the reply. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 76 | 仍存在 | Failed saves remain explicit so you can tell what was actually persisted. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 78 | 仍存在 | The workflow remains discussion → specification confirmation → execution authorization → implementation → verification → completion. Save every discussion turn in the same canonical SPEC; an unchanged turn does not increment its revision. A complete sourced review prepares the proposal; the user explicitly confirms the adopted contract in place before execution authorization is considered. Confirmation does not grant execution authority. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 80 | 仍存在 | ## Discussion, confirmation and correction |
| `governed-engineering-skills/docs/productivity/grilling.md` | 82 | 仍存在 | The shared workflow restores the relevant decision history and pending question, |
| `governed-engineering-skills/docs/productivity/grilling.md` | 83 | 仍存在 | then presents a complete proposal for explicit user confirmation. A completeness |
| `governed-engineering-skills/docs/productivity/grilling.md` | 84 | 仍存在 | check does not confirm it automatically. Decision choices have at least three |
| `governed-engineering-skills/docs/productivity/grilling.md` | 85 | 仍存在 | meaningful alternatives; numeric and clear free-text answers are supported. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 87 | 仍存在 | SPEC saving uses a short shared lock with a 30-second maximum wait and rereads the |
| `governed-engineering-skills/docs/productivity/grilling.md` | 88 | 仍存在 | latest version before saving. Any SPEC revision requires fresh execution authority. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 89 | 仍存在 | With an unchanged confirmed SPEC, implementation and correction use one managed |
| `governed-engineering-skills/docs/productivity/grilling.md` | 90 | 仍存在 | entry. The result a change must produce is checked after that change. Definitions |
| `governed-engineering-skills/docs/productivity/grilling.md` | 91 | 仍存在 | are rebuilt from SPEC; missing verification selectors or evidence remain explicit |
| `governed-engineering-skills/docs/productivity/grilling.md` | 92 | 仍存在 | and cannot be reported as completed acceptance. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 94 | 仍存在 | See [spec-governance](https://aihero.dev/skills-spec-governance) for the shared |
| `governed-engineering-skills/docs/productivity/grilling.md` | 95 | 仍存在 | responsibility and [implement](https://aihero.dev/skills-implement) for execution. |
| `governed-engineering-skills/docs/productivity/grilling.md` | 97 | 仍存在 | ## Upstream integration |
| `governed-engineering-skills/docs/productivity/grilling.md` | 99 | 仍存在 | The fork retains one persisted decision at a time. Phrase the question so a yes accepts the recommended answer; facts remain the agent's responsibility. |
| `governed-engineering-skills/docs/engineering/code-review.md` | 1 | 仍存在 | Availability: |
| `governed-engineering-skills/docs/engineering/code-review.md` | 3 | 仍存在 | Install **Governed Engineering Skills** in Codex from the personal Git Marketplace or in Claude Code as the `mattpocock-skills` plugin, then start a new Codex task or Claude Code session. |
| `governed-engineering-skills/docs/engineering/code-review.md` | 99 | 仍存在 | Its closest neighbour is [implement](https://aihero.dev/skills-implement), which drives the build and calls this as its own review pass before committing; upstream, the spec it checks against is produced by [to-spec](https://aihero.dev/skills-to-spec) and [to-tickets](https://aihero.dev/skills-to-tickets). When you're unsure which skill or flow fits, [ask-matt](https://aihero.dev/skills-ask-matt) routes you. |
| `governed-engineering-skills/docs/engineering/code-review.md` | 101 | 仍存在 | Project verification requirements now follow the current specification across reloads and short continuation commands. The workflow distinguishes implementation progress from acceptance: missing hardware evidence cannot be replaced by host tests or a successful build. The shared validation plan records the applicable layers and their evidence sources. |
| `governed-engineering-skills/docs/engineering/code-review.md` | 103 | 仍存在 | ## Test and evidence boundaries |
| `governed-engineering-skills/docs/engineering/code-review.md` | 105 | 仍存在 | Tests now have explicit Module or Flow ownership under `tests/`. Authored validation |
| `governed-engineering-skills/docs/engineering/code-review.md` | 106 | 仍存在 | plans stay under `validation/`; each execution keeps its own immutable run under |
| `governed-engineering-skills/docs/engineering/code-review.md` | 107 | 仍存在 | `artifacts/`. This keeps specifications readable and prevents later runs from |
| `governed-engineering-skills/docs/engineering/code-review.md` | 108 | 仍存在 | replacing the evidence they cite. Whole-project checks include existing files and |
| `governed-engineering-skills/docs/engineering/code-review.md` | 109 | 仍存在 | report misplaced files and broken references. Layout does not impose language |
| `governed-engineering-skills/docs/engineering/code-review.md` | 110 | 仍存在 | analysis, dependency or isolation proofs; independent architecture and runtime |
| `governed-engineering-skills/docs/engineering/code-review.md` | 111 | 仍存在 | verification requirements remain applicable; project-specific retention and Git ignore choices remain separate. |
| `governed-engineering-skills/docs/engineering/code-review.md` | 113 | 仍存在 | ## Upstream integration |
| `governed-engineering-skills/docs/engineering/code-review.md` | 115 | 仍存在 | Review searches all documented coding-standard sources and runs both review subagents in parallel. Tracker references are fetched through the configured tracker workflow; a resolved local canonical spec remains authoritative. |
| `governed-engineering-skills/README.md` | 25 | 仍存在 | ## Installation |
| `governed-engineering-skills/README.md` | 27 | 仍存在 | Clone this repository, open the `governed-engineering-skills/` directory, then run the native launcher: |
| `governed-engineering-skills/README.md` | 29 | 仍存在 | - Windows: double-click **`Install Governed Engineering Skills.cmd`**. |
| `governed-engineering-skills/README.md` | 30 | 仍存在 | - Ubuntu, Debian, Fedora, or RHEL with GNOME, KDE Plasma, or Xfce: |
| `governed-engineering-skills/README.md` | 31 | 仍存在 | double-click **`Install Governed Engineering Skills.desktop`**. On the first |
| `governed-engineering-skills/README.md` | 32 | 仍存在 | launch, use the desktop environment's **Allow Launching** or equivalent trust |
| `governed-engineering-skills/README.md` | 33 | 仍存在 | action if prompted. The installer opens in the configured terminal, displays |
| `governed-engineering-skills/README.md` | 34 | 仍存在 | its exit code, and waits for Enter before closing. |
| `governed-engineering-skills/README.md` | 35 | 仍存在 | - Linux terminal: run **`./Install Governed Engineering Skills.sh`**. |
| `governed-engineering-skills/README.md` | 37 | 仍存在 | Cinnamon, MATE, and other Freedesktop-compatible environments may also launch |
| `governed-engineering-skills/README.md` | 38 | 仍存在 | the desktop entry, but are supported on a best-effort basis. |
| `governed-engineering-skills/README.md` | 40 | 仍存在 | When launched by double-click, the installer asks which tool to install for: |
| `governed-engineering-skills/README.md` | 41 | 仍存在 | **Codex Desktop and CLI**, **Claude Code**, or **both**. Choose without the prompt |
| `governed-engineering-skills/README.md` | 42 | 仍存在 | from a terminal with `-Target codex\|claude\|both` on Windows |
| `governed-engineering-skills/README.md` | 43 | 仍存在 | (`scripts/install-marketplace.ps1`) or `--target=codex\|claude\|both` on Linux. |
| `governed-engineering-skills/README.md` | 44 | 仍存在 | Non-interactive runs without a target install for Codex, as before. |
| `governed-engineering-skills/README.md` | 48 | 仍存在 | For Codex, the launchers install missing Git, Node.js/npm, and a verified |
| `governed-engineering-skills/README.md` | 49 | 仍存在 | minimum Codex CLI through `winget`, `apt`, or `dnf`; start device authentication |
| `governed-engineering-skills/README.md` | 50 | 仍存在 | when needed; add or upgrade the `governed-engineering` Git Marketplace; and |
| `governed-engineering-skills/README.md` | 51 | 仍存在 | install the Plugin in place. Existing compatible newer Codex versions are |
| `governed-engineering-skills/README.md` | 52 | 仍存在 | retained. Start a new Codex task afterward so the refreshed Skills are loaded. |
| `governed-engineering-skills/README.md` | 54 | 仍存在 | The Codex installer consumes the generated `marketplace-release` Codex |
| `governed-engineering-skills/README.md` | 55 | 仍存在 | distribution. ChatGPT web does not provide this personal account with Git |
| `governed-engineering-skills/README.md` | 56 | 仍存在 | Marketplace installation, so it is not a supported installation surface for this |
| `governed-engineering-skills/README.md` | 59 | 仍存在 | ### Claude Code |
| `governed-engineering-skills/README.md` | 61 | 仍存在 | For Claude Code, the launchers install missing Git, then use the existing |
| `governed-engineering-skills/README.md` | 62 | 仍存在 | `claude` CLI to add or update the `mattpocock` Marketplace from |
| `governed-engineering-skills/README.md` | 63 | 仍存在 | `ShinWeiPeng/skills` and install the `mattpocock-skills` Plugin at user scope. |
| `governed-engineering-skills/README.md` | 64 | 仍存在 | They do not install Claude Code itself: if `claude` is not on `PATH`, install |
| `governed-engineering-skills/README.md` | 65 | 仍存在 | [Claude Code](https://code.claude.com/docs/en/setup) first, open a new terminal, |
| `governed-engineering-skills/README.md` | 66 | 仍存在 | then rerun the launcher. The same result by hand: |
| `governed-engineering-skills/README.md` | 69 | 仍存在 | claude plugin marketplace add ShinWeiPeng/skills |
| `governed-engineering-skills/README.md` | 70 | 仍存在 | claude plugin install mattpocock-skills@mattpocock --scope user |
| `governed-engineering-skills/README.md` | 73 | 仍存在 | Update later with `claude plugin marketplace update mattpocock`. Start a new |
| `governed-engineering-skills/README.md` | 74 | 仍存在 | Claude Code session afterward so the refreshed Skills are loaded. |
| `governed-engineering-skills/README.md` | 76 | 仍存在 | After the Claude Code plugin is installed, the launchers check for |
| `governed-engineering-skills/README.md` | 77 | 仍存在 | `discussion-picker-hook/` at the repository root, the Claude Code |
| `governed-engineering-skills/README.md` | 78 | 仍存在 | reminder that sends engineering requests to ask-matt and asks for |
| `governed-engineering-skills/README.md` | 79 | 仍存在 | working-backwards, ask-matt or doc-coauthoring at each new discussion. If it is |
| `governed-engineering-skills/README.md` | 80 | 仍存在 | missing they ask whether to install it from the same checkout (Python 3 is |
| `governed-engineering-skills/README.md` | 81 | 仍存在 | needed for that step); `-NonInteractive` / `--non-interactive` runs only print a |
| `governed-engineering-skills/README.md` | 82 | 仍存在 | hint. Installing with `claude plugin install` directly skips this check. |
| `governed-engineering-skills/README.md` | 84 | 仍存在 | ### Per-repository setup |
| `governed-engineering-skills/README.md` | 86 | 仍存在 | In Codex or Claude Code, run `/setup-matt-pocock-skills` once per repository |
| `governed-engineering-skills/README.md` | 87 | 仍存在 | when using the repository-governed engineering workflows. It configures the |
| `governed-engineering-skills/README.md` | 88 | 仍存在 | local issue tracker, triage labels, and documentation locations used by the |
| `governed-engineering-skills/README.md` | 89 | 仍存在 | engineering workflows. The compatibility inventory records required agent, |
| `governed-engineering-skills/README.md` | 90 | 仍存在 | repository, terminal, and device capabilities; it is not a ChatGPT web support |
| `governed-engineering-skills/README.md` | 131 | 仍存在 | Here's an example [glossary](https://github.com/mattpocock/course-video-manager/blob/076a5a7a182db0fe1e62971dd7a68bcadf010f1c/GLOSSARY.md) (still named `GLOSSARY.md` at that pinned commit, from before the skills renamed the convention), from my `course-video-manager` repo. Which one is easier to read? |
| `governed-engineering-skills/README.md` | 195 | 仍存在 | User-invoked skills orchestrate explicit requests. Model-invoked skills are also |
| `governed-engineering-skills/README.md` | 196 | 仍存在 | available automatically when their task fits. The fork retains automatic governed |
| `governed-engineering-skills/README.md` | 197 | 仍存在 | routing for engineering work. |
| `governed-engineering-skills/README.md` | 203 | 仍存在 | - **[implement](./skills/engineering/implement/SKILL.md)**: Implement a piece of work based on a spec or set of tickets. |
| `governed-engineering-skills/README.md` | 204 | 仍存在 | - **[implement-spec](./skills/engineering/implement-spec/SKILL.md)**: Implement the result of /to-spec and /to-tickets in code. |
| `governed-engineering-skills/README.md` | 205 | 仍存在 | - **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)**: Scan an existing codebase for deepening and data-flow opportunities, compare execution cost, real-time feasibility, maintainability, extensibility, and model evidence, present candidates as a visual HTML report, then grill through the selected candidate. |
| `governed-engineering-skills/README.md` | 206 | 仍存在 | - **[retro](./skills/engineering/retro/SKILL.md)**: Conduct a retrospective on a coding session. |
| `governed-engineering-skills/README.md` | 207 | 仍存在 | - **[setup-matt-pocock-skills](./skills/engineering/setup-matt-pocock-skills/SKILL.md)**: Configure this repo for the engineering skills — set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before first use of the other engineering skills. |
| `governed-engineering-skills/README.md` | 208 | 仍存在 | - **[to-spec](./skills/engineering/to-spec/SKILL.md)**: Turn the current conversation into a spec and publish it to the project issue tracker — no interview, just synthesis of what you've already discussed. |
| `governed-engineering-skills/README.md` | 209 | 仍存在 | - **[to-tickets](./skills/engineering/to-tickets/SKILL.md)**: Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker — edges as text in one file per ticket locally, or native blocking links on a real tracker. |
| `governed-engineering-skills/README.md` | 210 | 仍存在 | - **[triage](./skills/engineering/triage/SKILL.md)**: Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, and write agent-ready briefs. |
| `governed-engineering-skills/README.md` | 214 | 仍存在 | - **[ask-matt](./skills/engineering/ask-matt/SKILL.md)**: Automatically route every software-engineering request, including implementation, modification, debugging, review, code explanation, tests, architecture, and deployment. Model-invoked; users never need to name this skill. |
| `governed-engineering-skills/README.md` | 215 | 仍存在 | - **[clarify-improvement-proposals](./skills/engineering/clarify-improvement-proposals/SKILL.md)**: Clarify every unresolved ambiguity before producing an improvement proposal, then present rendered Markdown with explicit impacts, tradeoffs, and evidence-backed validation. Invoke implicitly for 改善方案、改進方案、優化方案、重構方案、架構改善、設計改善、改善建議、優化建議、方案比較、方案評估、技術選型、提出建議、怎麼改比較好, and equivalent English requests to propose, compare, review, optimize, refactor, or plan improvements. Do not invoke for a direct copyedit, translation, or wording-only change that does not ask for a proposal or design decision. Invoke explicitly by name (`clarify-improvement-proposals`). |
| `governed-engineering-skills/README.md` | 216 | 仍存在 | - **[code-review](./skills/engineering/code-review/SKILL.md)**: Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/spec asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to \"review since X\". |
| `governed-engineering-skills/README.md` | 217 | 仍存在 | - **[codebase-design](./skills/engineering/codebase-design/SKILL.md)**: Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportunities, decide where a seam goes, make code more testable or AI-navigable, or when another skill needs the deep-module vocabulary. |
| `governed-engineering-skills/README.md` | 218 | 仍存在 | - **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)**: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow. |
| `governed-engineering-skills/README.md` | 219 | 仍存在 | - **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)**: Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR. |
| `governed-engineering-skills/README.md` | 220 | 仍存在 | - **[engineering-risk-routing](./skills/engineering/engineering-risk-routing/SKILL.md)**: Classify engineering tasks with ordered hard triggers, select required proposal, architecture, code-flow, and runtime-evidence gates, and return a deterministic RoutingDecision. Use when ask-matt or another engineering skill needs a risk class, required gates, PASS/BLOCKED status, next skill, or return-to-flow target. Do not use for standalone learning-note or HackMD creation. |
| `governed-engineering-skills/README.md` | 221 | 仍存在 | - **[explain-code-flow](./skills/engineering/explain-code-flow/SKILL.md)**: Guide developers through existing code using governed System and L0/L1 Parent views, end-to-end Flows, and progressively deeper explanations. Use for every code-understanding request, including implicit questions such as what code does, how data reaches a driver or other sink, where state changes, or why a branch exists, even when the user does not say explain or trace. Route project or composition-root questions to Level 0, Parent or cross-module from-A-to-B behavior to Level 1, modules and symbols to Level 2, and code regions to Level 3. Keep implementation, debugging, and code-review skills primary when the user's goal is to change, diagnose, or review code. Require supported formal architecture governance for System and Parent guidance, and coordinate with the `govern-modular-event-architecture` skill when it is missing, stale, invalid, or unsupported. |
| `governed-engineering-skills/README.md` | 222 | 仍存在 | - **[formatter-governance](./skills/engineering/formatter-governance/SKILL.md)**: Select, verify, and report repository-aware formatter policy before modifying engineering work. Use for greenfield formatter defaults, existing-project style preservation, safe scaffold preflight, formatter checks, and format-write authorization. |
| `governed-engineering-skills/README.md` | 223 | 仍存在 | - **[govern-modular-event-architecture](./skills/engineering/govern-modular-event-architecture/SKILL.md)**: Govern cross-language modular event architecture, production-source boundaries, named-type and runtime-state ownership, product algorithms, and hard/soft real-time scheduling analysis. Use when the agent creates, reviews, explains, improves, or refactors architecture or algorithms; changes structs, classes, enums, unions, typedefs, DTOs, schemas, runtime state, configuration, ports, events, callbacks, adapters, module boundaries, data flow, execution units, Tasks, priorities, activation rates, core allocation, generated production sources, or architecture views; or checks conformance. Enforce schema 2.2.0 with exact 2.1.0 compatibility, authoring-first L0-L3+ responsibilities, pre-code boundary/type/state/scheduling gates, Type Catalogs, dependency inversion, contracts, fail-closed C/C++ AST evidence, Algorithm Design Records, Description Views, ADR-controlled exceptions, and validation. Invoke explicitly by name (`govern-modular-event-architecture`). |
| `governed-engineering-skills/README.md` | 224 | 仍存在 | - **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)**: Interview engineering work when durable project context exists but implementation is absent. Model-invoked by ask-matt; users need not name it. |
| `governed-engineering-skills/README.md` | 225 | 仍存在 | - **[pr](./skills/engineering/pr/SKILL.md)**: Use when writing a PR body. |
| `governed-engineering-skills/README.md` | 226 | 仍存在 | - **[prototype](./skills/engineering/prototype/SKILL.md)**: Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like. |
| `governed-engineering-skills/README.md` | 227 | 仍存在 | - **[research](./skills/engineering/research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent. |
| `governed-engineering-skills/README.md` | 228 | 仍存在 | - **[resolving-merge-conflicts](./skills/engineering/resolving-merge-conflicts/SKILL.md)**: Use when you need to resolve an in-progress git merge/rebase conflict. |
| `governed-engineering-skills/README.md` | 229 | 仍存在 | - **[spec-governance](./skills/engineering/spec-governance/SKILL.md)**: Persist, reconcile, materialize, reopen, resolve, and verify the canonical repository specification for every modifying engineering change set. Model-invoked by ask-matt and delivery workflows. |
| `governed-engineering-skills/README.md` | 230 | 仍存在 | - **[tdd](./skills/engineering/tdd/SKILL.md)**: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests. |
| `governed-engineering-skills/README.md` | 231 | 仍存在 | - **[validate-on-device](./skills/engineering/validate-on-device/SKILL.md)**: Collect and evaluate bounded runtime evidence from physical devices and operating-system applications. Use for on-device validation, hardware tests, firmware boot/timing/peripheral checks, COM or TCP capture, Windows ETW/WPR, Linux perf/ftrace, iOS Instruments/XCTest, guided user-operated testing, structured VAL_* logs, statistical high-frequency evidence, capability probes, permission gates, and PASS/FAIL/BLOCKED evidence bundles. Do not invoke for ordinary unit tests, build-only checks, static code review, or code explanation without runtime validation. Invoke explicitly by name (`validate-on-device`). |
| `governed-engineering-skills/README.md` | 232 | 仍存在 | - **[verification-ladder](./skills/engineering/verification-ladder/SKILL.md)**: Plan and govern module-contract, SIL, Adapter Contract, PIL, HIL, and System/Soak verification when engineering claims span host, target, hardware, or long-duration environments. Use for layered verification planning and evidence-authority decisions; use TDD for the implementation loop and validate-on-device for selected device execution. |
| `governed-engineering-skills/README.md` | 233 | 仍存在 | - **[wayfinder](./skills/engineering/wayfinder/SKILL.md)**: Plan a huge chunk of work — more than one agent session can hold — as a shared map of decision tickets on your issue tracker, and resolve them one at a time until the way to the destination is clear. |
| `governed-engineering-skills/README.md` | 234 | 仍存在 | - **[wizard](./skills/engineering/wizard/SKILL.md)**: Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover. Don't invoke this for steps the agent can perform itself. |
| `governed-engineering-skills/README.md` | 240 | 仍存在 | - **[handoff](./skills/productivity/handoff/SKILL.md)**: Compact the current conversation into a handoff document for another agent to pick up. |
| `governed-engineering-skills/README.md` | 241 | 仍存在 | - **[teach](./skills/productivity/teach/SKILL.md)**: Teach the user a new skill or concept, within this workspace. |
| `governed-engineering-skills/README.md` | 242 | 仍存在 | - **[to-questionnaire](./skills/productivity/to-questionnaire/SKILL.md)**: Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| `governed-engineering-skills/README.md` | 243 | 仍存在 | - **[wait-what](./skills/productivity/wait-what/SKILL.md)**: Stop. That last message did not land: re-pitch it. |
| `governed-engineering-skills/README.md` | 247 | 仍存在 | - **[grill-me](./skills/productivity/grill-me/SKILL.md)**: Interview a greenfield engineering request when both implementation and durable project context are absent. Model-invoked by ask-matt; users need not name it. |
| `governed-engineering-skills/README.md` | 248 | 仍存在 | - **[grilling](./skills/productivity/grilling/SKILL.md)**: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. |
| `governed-engineering-skills/README.md` | 249 | 仍存在 | - **[writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md)**: Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md. |
| `governed-engineering-skills/AGENTS.md` | 1 | 仍存在 | Read and follow `CLAUDE.md` for repository-specific rules. |
| `governed-engineering-skills/AGENTS.md` | 3 | 仍存在 | For every software-engineering request, enter through the model-invoked |
| `governed-engineering-skills/AGENTS.md` | 4 | 仍存在 | `ask-matt` Skill. Let `ask-matt` classify read-only work versus modifying work |
| `governed-engineering-skills/AGENTS.md` | 5 | 仍存在 | and select supporting governed Skills. `grilling` owns every engineering discussion |
| `governed-engineering-skills/AGENTS.md` | 6 | 仍存在 | and its saved working record; ask questions only for genuinely unresolved user decisions. |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 3 | 仍存在 | "version": "1.4.0", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 4 | 仍存在 | "description": "Governed agent skills for real engineering in Claude Code and Codex, based on Matt Pocock's skills: grilling, spec/ticket flows, TDD, code review, domain modelling and more.", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 10 | 仍存在 | "repository": "https://github.com/ShinWeiPeng/skills", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 23 | 仍存在 | "./skills/engineering/clarify-improvement-proposals", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 28 | 仍存在 | "./skills/engineering/engineering-risk-routing", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 29 | 仍存在 | "./skills/engineering/explain-code-flow", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 30 | 仍存在 | "./skills/engineering/formatter-governance", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 31 | 仍存在 | "./skills/engineering/govern-modular-event-architecture", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 39 | 仍存在 | "./skills/engineering/resolving-merge-conflicts", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 42 | 仍存在 | "./skills/engineering/spec-governance", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 47 | 仍存在 | "./skills/engineering/validate-on-device", |
| `governed-engineering-skills/.claude-plugin/plugin.json` | 48 | 仍存在 | "./skills/engineering/verification-ladder", |
