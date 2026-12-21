---
name: explain-code-flow
description: Help a developer get familiar with existing code, one reading level at a time, from the whole project down to a single branch. Use for every code-understanding request, including implicit questions such as what code does, how data reaches a driver or other sink, where state changes, or why a branch exists, even when the user does not say explain or trace. Works on any project; no architecture files are required. Keep implementation, debugging, and code-review skills primary when the user's goal is to change, diagnose, or review code.
---

# Explain code flow

Help a developer who can program but does not know this project get familiar with it. Start where they ask, expand one level at a time, and back every claim with a link to the code. Default to Traditional Chinese; keep identifiers and technical terms as they are in the code.

This skill only reads. It never changes source, runs the application, or operates hardware to explain something; ask before using any dynamic evidence.

## Route the request

Treat every request whose main intent is to understand existing code as in scope, even when it is phrased as a factual question. Keep follow-up questions about the same code here, and keep the breadcrumb across turns.

When the user's goal is different, another skill leads and this one only supports it:

- Adding, fixing or refactoring code: `tdd` leads; explain only the path the change depends on.
- Something is broken, failing or slow: `diagnosing-bugs` leads; explain only the relevant path.
- Reviewing a change: `code-review` leads; explain only the context the review needs.
- An attached document, slide deck or diagram does not replace the explanation; treat it as context.

| Request | Reading level |
|---|---|
| `介紹這個專案` or selecting `main` | Level 0 System |
| `講解專案內多關節路徑規劃到實際 driver 輸出` | Level 1 Flow |
| `MJ_SetupTrajectory() 做什麼？` | Level 2 Module or symbol |
| `第 120 到 145 行的 branch 為什麼 early return？` | Level 3 Code region |
| `修正 MJ_SetupTrajectory() 的 bug` | `tdd` or `diagnosing-bugs` leads; this skill supports |

## Reading levels

| Reading level | Trigger | Result |
|---|---|---|
| Level 0 - System | Introduce the project, or select `main` or another entry point | The project map and a reading route |
| Level 1 - Flow | One end-to-end behaviour, or a path from A to B across modules | That flow, step by step |
| Level 2 - Module or symbol | A module, class, function, method or public symbol | Its contract, mechanism, callers and dependencies |
| Level 3 - Code region | Statements, branches or a narrow region | Control flow and data or state changes |

Expand one level per follow-up unless the user asks for another depth.

If the project has architecture documents (an `ARCHITECTURE.md`, ADRs, a module manifest, design notes), read them first and use their module names, but check every claim against the code: when they disagree, say so and trust the code.

## Gather evidence

1. Inventory the source with `rg --files`: source, headers, build files, configuration, generated code, documentation and tests.
2. Use `rg` to find entry points, composition (where objects, tasks and drivers are created and wired), registrations, handlers, callbacks, interrupts, tasks, queues and tests. Use an LSP, call hierarchy or AST index when one is available.
3. Trace project-owned code far enough to establish sources, transformations, state, side effects, errors and sinks.
4. Stop at framework, library, generated-code, driver and external-service boundaries: explain the data exchanged and the expected result without expanding their internals.
5. Record reflection, dependency injection, configuration-selected implementations, function pointers and dynamic registration as uncertainty.

Label important conclusions:

- `已確認`: directly supported by inspected code.
- `推論`: a reasoned interpretation not directly established.
- `待確認`: evidence is missing, ambiguous or runtime-dependent.

Link every file and symbol claim to its file and line. If a symbol cannot be verified, link only the file and write `待確認／symbol 未驗證`; never invent a line number.

## Level 0: the project map

Use these headings, in this order:

```markdown
## 1. 專案定位
## 2. 架構地圖
## 3. 開發者閱讀導覽
## 4. 完整資料流索引
## 5. 開發任務索引
## 6. 架構與資料流風險
## 7. 下一層導讀選項
```

1. **專案定位:** purpose, runtime (MCU, RTOS, OS, language), deployment form, system boundary, external interfaces and entry points.
2. **架構地圖:** a Mermaid diagram of the main modules and how they depend on each other, plus a table of each module's purpose and source path. Do not expand every module here.
3. **開發者閱讀導覽:** a reading route from entry point and wiring, through the main flows, down to drivers, state, errors and tests.

   | 階段 | 閱讀目標 | 檔案／符號 | 為何現在讀 | 閱讀重點 | 完成判準 | 下一站 |
   |---|---|---|---|---|---|---|

4. **完整資料流索引:** every end-to-end flow you found.

   | Flow | Trigger | 主要路徑 | 成功結果 | Error branches | 程式錨點 | 可深入節點 |
   |---|---|---|---|---|---|---|

5. **開發任務索引:** common change tasks mapped to where to start.

   | 開發任務 | 相關 Flow | 從哪裡開始 | 關鍵檔案／符號 | 設定／資料 | 相關測試 | 修改風險 |
   |---|---|---|---|---|---|---|

6. **架構與資料流風險:** evidence-backed issues such as hidden state, unclear ownership, blocking work in an ISR or async context, races, unchecked errors and lossy conversions, each with its source anchor. Do not propose a redesign unless asked.
7. **下一層導讀選項:** the flows, modules and symbols the user can pick next, each with a one-line reason.

For a large project keep the indexes complete and expand details only for what the user picks.

## Level 1: one flow

Show the breadcrumb, then:

1. trigger, source data and entry point;
2. a Mermaid sequence diagram across the participating modules;
3. the ordered steps:

   | # | Module | Action | Receives | Emits | State changes | Side effects | 程式錨點 |
   |---|---|---|---|---|---|---|---|

4. success result and committed state;
5. every error branch and how it is handled, or `待確認` when it cannot be determined;
6. timing boundaries: tasks, threads, interrupts, queues, callbacks, and which context each step runs in;
7. risks.

## Level 2: one module or symbol

- **做什麼:** responsibility and observable result.
- **如何使用:** callers, inputs, outputs, preconditions and lifecycle.
- **如何實作:** important branches, delegated calls, algorithms, state and errors.
- **為何在這一層:** where it sits among the modules and flows.

Include parameter and return meaning, side effects, concurrency assumptions, callers and callees with links.

## Level 3: one code region

Keep only enough upper context to orient the reader. Explain incoming values and state; conditions, loops, early returns and dispatch; conversions and mutations; calls and side effects; and outgoing values, state, errors and the next location.

## Close every Level 1 to 3 answer

End with:

```markdown
### 精簡導覽

- **目前所在層級與 breadcrumb：** <reading level and path>
- **資料或呼叫從哪裡來：** <immediate upstream source with links>
- **建議接著閱讀的節點：** <flow, module, symbol or branch to pick next>
- **可返回的上層 Flow：** <owning flow, or 無>
```

## Save only on request

Answer in the conversation. If the user asks to save the explanation, ask where, then write Markdown there.
