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

The agent reaches for it automatically: `implement` and `implement-spec` call it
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
- A project that had no recorded checks gains them in its build system and README.
