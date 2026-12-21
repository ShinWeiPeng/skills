# CLAUDE.md performance goal table

The project's `CLAUDE.md` holds one table that names each module's performance goal. Claude Code loads `CLAUDE.md` in every session and again after compaction, so the trigger line above the table is always in view.

## Template

Copy this into the project's `CLAUDE.md`:

```markdown
## Performance goals

討論設計或改這些模組前，先用 Skill 工具載入 optimizing-performance。

| Module | Paths | Goal | Metric | Threshold override | Baseline |
|---|---|---|---|---|---|
| sensing | `main/sensing/` | save CPU | average CPU load (%) | none | `perf/baseline/sensing.json` |
| control loop | `main/control/` | on time | worst-case loop time (µs), deadline 100 µs | none | `perf/baseline/control.json` |
| training | `src/training/` | save RAM, multi-core speedup | peak RAM (MB), speedup on 8 workers | RAM +5% | `perf/baseline/training.json` |
```

The rows are examples; replace them with the project's own modules.

## Columns

- **Module**: a name the user recognises.
- **Paths**: the folders or files that belong to the module, so you can tell whether a change touches it.
- **Goal**: one or more of on time, save CPU, save RAM, multi-core speedup.
- **Metric**: what is measured and its unit; for on time, also the deadline.
- **Threshold override**: `none` uses the default thresholds in `SKILL.md`; otherwise the module's own limit.
- **Baseline**: the module's baseline file (see `baseline.md`).

## Building the table

1. List the modules from the code, or from the discussion in a new project.
2. Ask the user about one module at a time: its goal, metric and, for on time, the deadline.
3. Record the answers in the SPEC. Write the table into `CLAUDE.md` as the first step after 開始執行.
4. When modules are added, split or removed, update the table in the same change.

## A project with only AGENTS.md

Claude Code reads `CLAUDE.md`, not `AGENTS.md`. Create a `CLAUDE.md` whose first line imports the existing file, then add the table below it:

```markdown
@AGENTS.md

## Performance goals
...
```
