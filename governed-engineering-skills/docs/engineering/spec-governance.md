## What it does

`spec-governance` keeps one SPEC file per engineering change in `specs/SPEC-####-<slug>.md`. Three rules are the whole skill: one SPEC per change, every answer written into the SPEC before the next question, and product changes only after the SPEC is confirmed and you say **開始執行**.

It is deliberately light. The earlier version checked revisions and hashes on every save and was skipped in most sessions; the SPEC files were written by hand anyway. What remains is a template and one script that checks the structure.

## When to reach for it

The agent reaches for it automatically through [ask-matt](https://aihero.dev/skills-ask-matt) whenever a change is discussed. You can also type `/spec-governance`.

## The SPEC

The template has Problem, Solution, Decisions, Discussion, Pending Question, Requirements, Acceptance Criteria, Out of Scope and Revision History. Every acceptance row names its verification layer: `開發機` for tests on the development machine, or `實機` for evidence from the real device through [validate-on-device](https://aihero.dev/skills-validate-on-device). `python scripts/check_spec.py <file>` checks the structure before the SPEC is presented or confirmed.

## Common questions

**Does a one-line fix need a SPEC?**
Yes. Every change, however small, gets its own SPEC and is discussed one question at a time.

**Does confirming the SPEC start the work?**
No. Confirmation fixes the contract; only 開始執行 starts product changes.

## It's working if

- No question is ever asked twice, because the answer is already in the SPEC.
- Nothing in your code changes until you say 開始執行.
