---
name: delivery-quality-gate
description: Run the functional tests, Lint, and Typecheck gate before any code-changing delivery is reported complete, in any project and language. Use before declaring a new feature, bug fix, or refactor done; when a project has no recorded Lint or Typecheck command; or when a delivery report must list check results. Model-invoked by ask-matt after 開始執行.
---

# Delivery quality gate

Every delivery that changes program code passes this gate before it is reported
complete: new features, bug fixes, and refactors alike. The gate never lowers a
threshold to pass, and a missing result is never reported as success.

## 1. Find or record the check commands

1. Look for the project's own Lint, Typecheck, and test commands first: its build
   system (Makefile targets, `package.json` scripts, `pyproject.toml`,
   `Directory.Build.props`, solution or CMake settings), its CI workflow, and its
   README. When the project already defines a check, use it unchanged.
2. When Lint or Typecheck is missing, pick the tool from
   [references/tool-defaults.md](references/tool-defaults.md). For a language the
   table does not cover, search the project for an existing tool first; ask the user
   only when none is found.
3. Record every command you add in the project's existing build system. Only when
   the project has no build system, create `scripts/check` at the project root. In
   both cases, add a short README section that says how to run the checks.
   Adding these commands is a project change covered by that project's own SPEC and
   execution authorization.

## 2. Install missing tools only with consent

When a selected tool is not installed, list the exact install commands (for
example `pip`, `winget`, or `apt` inside WSL) and ask the user before running
them. If the user declines, or an install command fails, report the failed
command and its error message verbatim, mark that check `BLOCKED`, and do not
report the delivery as complete.

## 3. Ask the two delivery questions every time

Ask these on every delivery. Never reuse an answer from an earlier delivery.

- **Existing warnings.** When a check reports warnings or errors that existed
  before this change, ask whether to fix all of them before delivery, or to check
  and fully clean only the files this change touches. Never record a baseline that
  lets old findings pass. Skip this question when there are no pre-existing
  findings.
- **Hardware.** When the project talks to or needs hardware, ask whether hardware
  is available for this delivery. If it is, run on-device verification for the
  hardware-related behavior through the `validate-on-device` skill in addition to
  the automated tests. Skip this question when the project neither talks to nor
  needs hardware.

## 4. Functional tests

- Each change has at least one automated test that checks its externally visible
  behavior, and the whole test suite passes before delivery.
- A bug fix has an automated test that reproduces the bug and now passes.
- A refactor passes the whole existing test suite unchanged.

## 5. Report

Write the delivery report in the format of
[references/delivery-report.md](references/delivery-report.md). It lists four
items with the actual command and result for each: functional tests, Lint,
Typecheck, and format. If any of the four items is missing, `FAIL`, or `BLOCKED`,
do not report the delivery as complete.

## 6. Formatting

Keep the project's own formatter settings (for example `.clang-format`,
`pyproject.toml`, `.editorconfig`) and format only the code this change touched.
Never reformat whole files or the whole project: unrelated formatting noise hides
the real change in review. When the project has no formatter settings, ask the
user which formatter and settings to use before the first format, and record the
answer in the build system with the other check commands. A new project settles
this while agreeing its directory structure.
