# Delivery report format

Every code-changing delivery ends with this table. Each row shows the command that
actually ran and its result: `PASS`, `FAIL`, or `BLOCKED`.

| Check | Command | Result |
|---|---|---|
| Functional tests | `<test command>` | `PASS` / `FAIL` / `BLOCKED` |
| Lint | `<lint command>` | `PASS` / `FAIL` / `BLOCKED` |
| Typecheck | `<typecheck command>` | `PASS` / `FAIL` / `BLOCKED` |
| Format | `<format check command, changed files only>` | `PASS` / `FAIL` / `BLOCKED` |

Below the table, add:

- the answers to this delivery's existing-warnings and hardware questions, or why
  each was skipped;
- for every `FAIL` or `BLOCKED` row, the error output or the reason;
- on-device verification results, when hardware was available.

Report the delivery as complete only when all four rows are `PASS`. A missing row
counts as not complete.
