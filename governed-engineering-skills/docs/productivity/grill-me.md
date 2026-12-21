## What it does

`grill-me` starts the discussion for a brand-new project that has no code and no docs. It runs [grilling](https://aihero.dev/skills-grilling), one question at a time, and settles the directory structure first: where source, tests, test output and documentation live, and what Git tracks. When the whole project has been discussed, and before implementation starts, it agrees a performance goal for each module for [optimizing-performance](https://aihero.dev/skills-optimizing-performance).

## When to reach for it

The agent reaches for it automatically through [ask-matt](https://aihero.dev/skills-ask-matt) for a new project. For a project that already has docs, use [grill-with-docs](https://aihero.dev/skills-grill-with-docs).

## It's working if

- The first decisions in the SPEC are the folder layout and what Git ignores.
- Before implementation starts, the SPEC names a performance goal, or none, for each module.
