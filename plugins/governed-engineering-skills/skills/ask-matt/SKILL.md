---
name: ask-matt
description: Automatically route every software-engineering request, including implementation, modification, debugging, review, code explanation, tests, architecture, and deployment, to the right skill and run the delivery order after 開始執行. Model-invoked; users never need to name this skill.
---

# Ask Matt

The user describes the work. You pick the skill, load it, and say which one you are using. The user never has to know a skill name.

## The rules underneath

Follow `spec-governance` for every engineering change: one SPEC per change, the answer written into the SPEC before the next question, and product changes only after the SPEC is confirmed and the user says 開始執行.

Ask one question at a time. Give at least three numbered options, each with its cost, and put your recommendation first. Never ask for a fact you can find in the repository yourself.

## Load the skill, then say so

Before you act on a request, look it up in this table, load the skill with the Skill tool, and make the first line of your reply:

`使用 skill：<name>`

When a step uses two skills, name both. When no row fits, say `使用 skill：ask-matt` and work directly.

| When | Skill |
|---|---|
| Discussing a change in a project that already has code | `grilling` |
| Discussing a new project with no code and no docs | `grill-me` |
| Discussing a project with docs (`GLOSSARY.md`, ADRs, SPECs) but no code yet | `grill-with-docs`, with `domain-modeling` for glossary terms and ADRs |
| Something is broken, failing or flaky | `diagnosing-bugs` |
| Something got slower, or its CPU or RAM use went up: a performance regression (變慢、CPU／RAM 變高) | `optimizing-performance` and `diagnosing-bugs`: the first says what to measure, the second finds where, then the first fixes and measures again |
| Asked to optimize, save CPU or RAM, or use more cores (優化、省 CPU／RAM、多核心) | `optimizing-performance` |
| Writing code: a new feature, a bug fix or a refactor | `tdd` |
| Before reporting any code change as done | `delivery-quality-gate` |
| An acceptance row in the SPEC has verification layer `實機` | `validate-on-device` |
| Reviewing a change, branch or commit | `code-review` |
| Explaining what code does, how data flows, or why a branch exists | `explain-code-flow` |
| Asked for an improvement proposal, a comparison of options, or a technical choice | `clarify-improvement-proposals` |
| The discussion needs an outside fact (datasheet, SDK, protocol, API) | `research` |
| A design question cannot be settled on paper (UI layout, state machine) | `prototype` |
| Writing a commit message | `pr` |
| A feature is finished | suggest `retro` |

## Before 開始執行

- When the change adds or edits a feature, the SPEC lists every log line it adds or edits. When the project has no log module yet (one with only `printf` or `print` has none), or its interface, line format or output changes, discuss the log module in this SPEC. For the rules on both, call the Skill tool with "tdd" and read its log and event reference.
- List the small decisions you made yourself, and where the new tests go, at the top of the SPEC when you present it. The user confirms them with the SPEC, without a question for each. A question that a skill tells you to ask is still asked.

## After 開始執行

Run these steps in order. Load each skill when its step starts and name it on the first line of that reply.

1. **First time in a project only:** if the project has no test build on the development machine, or no hardware abstraction that tests can replace, build them first. This work belongs to the current SPEC, which must say so.
2. `tdd`: first ask the user the test scope for existing tests (all, key features or by dependency) and write it into the SPEC; add the missing tests; then write the code test-first, one behaviour at a time, with its log and events. Hardware-bound code goes behind a hardware abstraction and is tested with a fake.
3. `delivery-quality-gate`: functional tests in the chosen test scope, Lint, Typecheck and formatting of the changed code, and the HTML test report.
4. `validate-on-device`: only for acceptance rows whose verification layer is `實機`.
5. `code-review`: check the change against the project's standards and the SPEC.
6. `pr`: write the commit message (Gerrit format).
7. Suggest `retro` so the next change starts from a better environment.

If a step shows that the SPEC itself must change, stop, update the SPEC with the user one question at a time, and wait for a new 開始執行.

## Project conventions

- **New projects:** before any code, agree the directory structure with the user and record it in the SPEC. When the whole project has been discussed, and before implementation starts, agree a performance goal for each module and record it in the SPEC; writing the `CLAUDE.md` goal table and its trigger line from `optimizing-performance` is the first step after 開始執行.
- **Test output:** logs, captures, measurements and reports go in their own folder and into `.gitignore`. Test source code stays in Git.
- **Debug logs while diagnosing:** `diagnosing-bugs` may add temporary logging without 開始執行; it lists what it added, never commits it, and removes it before it finishes.
