---
"governed-engineering-skills": minor
---

Add the `delivery-quality-gate` skill. Before any code-changing delivery (new feature, bug fix or refactor) is reported complete, it runs functional tests, Lint and Typecheck in any project. It uses the project's own checks first; otherwise it records commands from a default table (Python, C#, C/C++ firmware, TypeScript/JavaScript) in the project's build system or `scripts/check` and the README. It installs missing tools only with consent and reports failures, asks every time how to handle pre-existing warnings and whether hardware is available, and ends with a four-row report of functional tests, Lint, Typecheck and format. `implement`, `implement-spec` and `ask-matt` now call it.
