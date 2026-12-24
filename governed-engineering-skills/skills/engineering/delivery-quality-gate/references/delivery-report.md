# Delivery report format

`scripts/make_test_report.py` prints this report in Traditional Chinese. Every
code-changing delivery ends with this table. Each row shows the command that
actually ran and its result: `PASS`, `FAIL`, or `BLOCKED`.

| Check | Command | Result |
|---|---|---|
| Functional tests | `<test command>` (scope: <all / key features / by dependency>) | `PASS` / `FAIL` / `BLOCKED` |
| Lint | `<lint command>` | `PASS` / `FAIL` / `BLOCKED` |
| Typecheck | `<typecheck command>` | `PASS` / `FAIL` / `BLOCKED` |
| Format | `<format check command, changed files only>` | `PASS` / `FAIL` / `BLOCKED` |

Below the table, add:

- the tests that actually ran, counted by feature (the HTML report names each), from the test scope in the change's SPEC;
- `Tests not run: N` and `Features not checked: N` with their names, as a reminder
  of the risk that remains;
- the features that could not be tested, and why;
- the features tested only with fakes, as not tested on real hardware;
- the acceptance rows marked `實機` and whether each has run;
- the existing tests whose expected values changed because this change
  deliberately changes that behaviour, as listed in the SPEC;
- the answers to this delivery's existing-warnings and hardware questions, or why
  each was skipped;
- for every `FAIL` or `BLOCKED` row, the error output or the reason;
- on-device verification results, when hardware was available.

Report the delivery as complete only when all four rows are `PASS` and every
acceptance row marked `實機` has passed. A missing row
counts as not complete.
