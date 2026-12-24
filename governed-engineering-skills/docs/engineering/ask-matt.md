## What it does

`ask-matt` is the front door for every engineering request. It looks the request up in a short skill table, loads the matching skill, and makes the first line of its reply `使用 skill：<name>`, so you always see which skill is doing the work. You never have to know a skill name.

It routes with a table, not a classifier. Before SPEC-0079 the routing ran through a separate script that most sessions skipped, so the skills behind it were almost never loaded. The table lives in `ask-matt` itself, which every engineering session loads.

## When to reach for it

You never type it: the agent reaches for it automatically on every software-engineering request. Type `/ask-matt` only when you want to see the map.

## The table and the delivery order

| When | Skill |
|---|---|
| Discussing a change in a project that has code | [grilling](https://aihero.dev/skills-grilling) |
| A new project with no code and no docs | [grill-me](https://aihero.dev/skills-grill-me) |
| Docs but no code yet | [grill-with-docs](https://aihero.dev/skills-grill-with-docs) and [domain-modeling](https://aihero.dev/skills-domain-modeling) |
| Something is broken, failing or flaky | [diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs) |
| Something got slower, or uses more CPU or RAM than before | [optimizing-performance](https://aihero.dev/skills-optimizing-performance) and [diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs): the first says what to measure, the second finds where, then the first fixes and measures again |
| Asked to optimize, save CPU or RAM, or use more cores | [optimizing-performance](https://aihero.dev/skills-optimizing-performance) |
| Writing code | [tdd](https://aihero.dev/skills-tdd) |
| Before reporting a code change as done | [delivery-quality-gate](https://aihero.dev/skills-delivery-quality-gate) |
| An acceptance row marked `實機` | [validate-on-device](https://aihero.dev/skills-validate-on-device) |
| Reviewing a change | [code-review](https://aihero.dev/skills-code-review) |
| Explaining code | [explain-code-flow](https://aihero.dev/skills-explain-code-flow) |
| An improvement proposal or technical choice | [clarify-improvement-proposals](https://aihero.dev/skills-clarify-improvement-proposals) |
| An outside fact the discussion needs | [research](https://aihero.dev/skills-research) |
| A design question paper cannot settle | [prototype](https://aihero.dev/skills-prototype) |
| A commit message | [pr](https://aihero.dev/skills-pr) |
| A finished feature | suggest [retro](https://aihero.dev/skills-retro) |

After you say **開始執行**, it runs: first-time test build and hardware abstraction if the project has none, then `tdd` (which first asks which features to check: all, key features or by dependency), `delivery-quality-gate` (which runs that scope and makes the HTML test report), `validate-on-device` for `實機` rows, `code-review`, and the commit message, then suggests `retro`.

A new project agrees a performance goal for each module before implementation starts; the first step after 開始執行 writes them into the `CLAUDE.md` goal table that [optimizing-performance](https://aihero.dev/skills-optimizing-performance) reads.

## Common questions

**Where did `implement`, `to-spec` and `wayfinder` go?**
They were removed in 0.28.0. `implement` could only be typed by hand, so the test-first and review steps it called never ran; `ask-matt` now runs those steps itself. The issue-tracker skills were removed because the work lives in `specs/` and Gerrit.

**Do I still need to say 開始執行?**
Yes. Discussion and SPEC writing never change your code; only the exact phrase 開始執行, for a confirmed SPEC, starts product changes.

## It's working if

- Every engineering reply starts with `使用 skill：<name>`.
- After 開始執行 you see `tdd`, then `delivery-quality-gate`, then `code-review` named in turn.
