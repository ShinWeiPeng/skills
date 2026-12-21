# Baseline files

Each module with a goal has one small baseline file. It is the number the regression check compares against.

## Where it lives

- The file is tracked in Git, at the path the goal table names (for example `perf/baseline/<module>.json`).
- Raw logs, captures and per-run outputs are not: they go in the project's test-output folder, which is listed in `.gitignore`.

## Format

```json
{
  "module": "sensing",
  "goal": "save CPU",
  "metric": "average CPU load",
  "unit": "%",
  "value": 18.4,
  "statistic": "median of 5 windows of 10 s",
  "environment": {"board": "ESP32-S3 DevKitC rev 1.1", "build": "release, IDF 5.2"},
  "commit": "3f2a91c",
  "date": "2026-12-21"
}
```

For Python, `environment` names the machine, CPU, physical cores, OS and Python version. Add one entry per metric when a module has two goals.

## When it is created and updated

- **No baseline yet:** measure on the commit before the change (for example in a separate worktree) and create the file before you change any code.
- **Different environment:** when the board, build settings, machine or Python version differs from the file's `environment`, measure the baseline again on the commit before the change, then compare.
- **After a passing regression check:** write the new numbers, environment and commit into the file in the same commit as the code change, so review sees the code and its numbers together.
- Never edit a number by hand, and never raise a baseline to make a failing check pass.
