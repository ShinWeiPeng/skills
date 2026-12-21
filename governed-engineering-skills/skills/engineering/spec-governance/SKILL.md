---
name: spec-governance
description: Keep one specification file per engineering change in `specs/SPEC-####-<slug>.md`, record every answer before the next question, and change product code only after the user says 開始執行. Model-invoked by ask-matt for every modifying engineering change, discussion included.
---

# Spec governance

Three rules. Nothing else is required.

1. **One SPEC per change.** Every change gets its own `specs/SPEC-####-<slug>.md`, including one-line fixes, typos, comments, configuration values and documentation. Take the next free number across `specs/` and every branch you can see; if the number is already used, take the next one.
2. **Answer first, then the next question.** Ask one question at a time. When the user answers, write the answer into the SPEC before asking anything else. A question that is already answered in the SPEC is never asked again.
3. **開始執行 before product changes.** Product source, tests, runtime configuration, generated output, Git commits and external actions wait until the SPEC is `confirmed` and the user says the exact phrase 開始執行 for it. Writing or revising the SPEC itself never needs it. A later change to a confirmed SPEC needs a new 開始執行.

## Writing the SPEC

Start from [references/spec-template.md](references/spec-template.md). Keep the file readable by a person: short sentences, one fact per line.

- Write the question you are about to ask under **Pending Question**, with its numbered options, before you ask it.
- When the user answers, move it to **Discussion** with the answer in the user's own words, then update **Decisions**. A new decision that replaces an older one says which ID it replaces.
- Every requirement has at least one acceptance criterion. Each acceptance row names its verification layer: `開發機` (tests on the development machine, fakes for hardware) or `實機` (on the real device through `validate-on-device`). Claims about timing, peripherals or interrupts are always `實機`.
- When the discussion is complete, present the whole SPEC once. Set `status: confirmed` only after the user explicitly confirms it. Confirmation is not 開始執行.
- After delivery, record the evidence for each acceptance row and set `status: implemented`. An implemented SPEC is never reopened; a later change gets a new SPEC that says which one it refines.

Check the structure before presenting or confirming:

```bash
python scripts/check_spec.py specs/SPEC-####-<slug>.md
```

It checks the front matter, the required sections, unique IDs, that every requirement has an acceptance row, that every acceptance row names `開發機` or `實機`, and that a confirmed SPEC has no pending question. It checks structure only, never whether the content is right.

## Reporting

Every time the SPEC is saved, say so in the reply with a link to the file, its status, a one-line summary of the change, and whether 開始執行 has been given. When it has not, end with: `SPEC 已完成，等待「開始執行」。`
