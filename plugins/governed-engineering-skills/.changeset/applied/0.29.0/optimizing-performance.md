---
"governed-engineering-skills": minor
---

Add the `optimizing-performance` skill (SPEC-0077). It reads each module's performance goal from the project's `CLAUDE.md` table (on time, save CPU, save RAM, multi-core speedup), walks a short C/C++ firmware or Python checklist before code is written, writes the module's metric and threshold into the SPEC's acceptance rows, and refuses to call an optimization done without before and after numbers. Default regression thresholds block a merge at +10% CPU or RAM, a speedup below 90% of the baseline, or any deadline miss; baseline files are tracked in Git and updated in the same commit as the code. `ask-matt` routes optimization requests to it and loads it together with `diagnosing-bugs` for performance regressions; `grill-me`, `grill-with-docs` and `ask-matt` agree each module's performance goal before a new project's implementation starts.
