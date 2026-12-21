---
name: grill-me
description: Interview a brand-new engineering project that has no code and no docs yet. Model-invoked by ask-matt; users need not name it.
---

Call the Skill tool with "grilling".

This is a new project, so settle the directory structure before anything else: where the source, the tests, the test output and the documentation live, and which of them Git tracks. Test output (logs, captures, measurements, reports) goes in its own folder and into `.gitignore`; test source code stays in Git. Record the agreed structure in the SPEC.

When the whole project has been discussed, and before implementation starts, list its modules and agree a performance goal for each module with the user, one module at a time: on time, save CPU, save RAM, multi-core speedup, or none. Record the goals in the SPEC. Writing them into the `CLAUDE.md` goal table and its trigger line, as `optimizing-performance` describes, is the first step after 開始執行.

An empty Git repository, a README, a template or an empty scaffold is not a codebase.
