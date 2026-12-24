---
"governed-engineering-skills": patch
---

Clean every Python script, tool and test so they pass the repository's ruff and mypy checks (SPEC-0085), without changing what they do. The architecture tools rename variables that were reused for values of another type, declare their validation helpers as type guards, and annotate JSON data as `dict[str, Any]`. Lines that cannot change without changing behaviour keep a `# noqa` or `# type: ignore` comment with the reason. The `sync-tools` command of the `tools/architecture` mirrors still cannot find `synchronize_tools`; that known defect is marked in the code and left for its own change.
