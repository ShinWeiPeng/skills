---
name: optimizing-performance
description: Keep code within each module's performance goal (on time, save CPU, save RAM, multi-core speedup) and prove every optimization with before and after numbers, for C/C++ firmware and Python. Use before discussing a design or changing code in a module listed in the project's CLAUDE.md performance goal table; when the user asks to optimize, save CPU or RAM, or use more cores (優化、省 CPU、省 RAM、多核心); and together with diagnosing-bugs when something got slower or its CPU or RAM use went up (變慢、CPU／RAM 變高). Model-invoked by ask-matt.
---

# Optimizing performance

You already know about copies, caches, false sharing and locks. This skill adds the discipline you would not keep on your own: work to each module's goal, measure the same way every time, and never call an optimization done without numbers.

## Read the module goals first

Before you discuss a design or change code, read the performance goal table in the project's `CLAUDE.md`. Each module has one or more goals:

- **on time**: worst-case latency, jitter, never miss the deadline.
- **save CPU**: average CPU load.
- **save RAM**: peak RAM.
- **multi-core speedup**: speedup over one worker, or throughput.

Let the goal decide the trade-off. An on-time loop takes a slower average to get a bounded worst case; a save-CPU module waits on interrupts or timers instead of polling. A module that is not in the table has no goal: skip this skill's checks and measurements for it.

While the change is discussed, write the module's metric and threshold into the SPEC's acceptance rows (see the regression check below).

No table yet: build one with the user, one module at a time, from [references/goal-table.md](references/goal-table.md). The table is a project file: record the goals in the SPEC first and write `CLAUDE.md` as the first step after 開始執行.

## Prevent while writing code

Before you write code in a module with a goal, walk the checklist for its language. Each one lists only the items that are easy to forget:

- C/C++ firmware: [references/firmware-c.md](references/firmware-c.md)
- Python: [references/python.md](references/python.md)

## Dedicated optimization

A dedicated optimization starts in one of three ways: the user asks for it; the regression check before merge finds a module got worse; or you notice an existing problem while working on something else. In the last two cases only propose it. It gets its own SPEC and its own 開始執行; never fix it in passing.

1. **Measure the baseline** on the code before the change, with the module's metric.
2. **Find where** the time or memory goes. When a measurement does not make the cause plain, call the Skill tool with "diagnosing-bugs" and give it the module's metric and threshold as the signal to find the cause with.
3. **Change** one thing at a time, guided by the goal and the checklist.
4. **Measure again** the same way, in the same environment.
5. **Compare** with the baseline and the threshold. Put both numbers in the reply and in the commit message.

No before and after numbers, not done. When a module has two goals, measure both: an improvement in one must not push the other over its threshold.

## Measure

- Use several runs and a stable statistic: the median for averages, the maximum for worst case. State the run count.
- Measure in the same environment as the baseline: same board and build, or same machine and Python version.
- Methods per language are in the two checklist references.
- A permanent measurement hook (for example a CPU-load report) is part of the project and its SPEC. Temporary probes are listed in your reply and removed before you finish.
- Ask the user before flashing, resetting or driving real hardware.

## Regression check before merge

Every change that touches a module with a goal gets an acceptance row in its SPEC that compares the module's metric with its baseline. Default thresholds, relative to the baseline value; a module may override them in the goal table:

| Goal | The merge is blocked when |
|---|---|
| save CPU | CPU load is more than 10% above the baseline (20.0% → above 22.0%) |
| save RAM | peak RAM is more than 10% above the baseline |
| multi-core speedup | the speedup is below 90% of the baseline |
| on time | the worst case is over the deadline, even once; no percentage applies |

Firmware rows use verification layer `實機` and run through `validate-on-device`. Python rows on the development machine use `開發機`. Over the threshold: stop, report both numbers, and do not report the delivery as complete.

## Baseline

Every module with a goal has a baseline file. Its format, where it lives, and when it is created or updated are in [references/baseline.md](references/baseline.md).
