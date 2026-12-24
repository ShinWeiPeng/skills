Availability:

Install **Governed Engineering Skills** in Codex from the personal Git Marketplace or in Claude Code as the `mattpocock-skills` plugin, then start a new Codex task or Claude Code session.

## What it does

The delivery quality gate stops any code-changing delivery from being reported
complete until functional tests, Lint, and Typecheck have actually run. It applies
to new features, bug fixes, and refactors, in any project and language.

It uses the project's own check commands first. When Lint or Typecheck is missing,
it adds a command from its default table (Python, C#, C/C++ firmware,
TypeScript/JavaScript) to the project's build system, or to `scripts/check` when
there is none, and explains it in the README. A missing tool is installed only
after you agree, and a failed install is reported with its error.

## When to reach for it

The agent reaches for it automatically: `ask-matt` calls it after 開始執行
before they report work complete. Name it yourself when you want a delivery
checked, or when a project has never recorded its Lint and Typecheck commands.

## Questions it asks every time

- **Existing warnings:** when checks find problems that were there before the
  change, fix them all first, or check and clean only the files this change
  touched. There is no baseline that lets old problems pass.
- **Hardware:** for a project that talks to or needs hardware, whether hardware is
  available. If it is, hardware behavior is also verified on the device.

## It's working if

- Every delivery ends with a four-row table: functional tests, Lint, Typecheck,
  and format, each with the command that ran and its result.
- A delivery with any missing, `FAIL`, or `BLOCKED` row is not called complete.
- Each change has at least one automated test, and a bug fix has a test that
  reproduces the bug.
- Existing tests run in the test scope chosen in the SPEC (all, key features, or
  by dependency; see [tdd](https://aihero.dev/skills-tdd)), and every one passes.
  The report lists the tests that ran, the tests not run and the features not
  checked.
- An HTML test report shows the evidence of every test: what was sent, the reply,
  and the events or log lines with their time and level. One shared program makes
  it from the record the tests write, so every project gets the same report. It
  needs Python 3.11 or newer.
- While an acceptance row for the real device has not run, the report says that
  the delivery is not complete yet.
- A project that had no recorded checks gains them in its build system and README.
