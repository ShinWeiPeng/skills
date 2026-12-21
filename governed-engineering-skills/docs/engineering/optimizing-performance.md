Availability:

Install **Governed Engineering Skills** in Codex from the personal Git Marketplace or in Claude Code as the `mattpocock-skills` plugin, then start a new Codex task or Claude Code session.

## What it does

The optimizing performance skill keeps code inside each module's performance
goal and proves every optimization with numbers. A project's `CLAUDE.md` names a
goal for each module: on time (worst case and deadline), save CPU, save RAM, or
multi-core speedup. The agent reads that goal before it discusses a design or
changes code in the module, walks a short checklist for C/C++ firmware or
Python, and writes the module's metric and threshold into the change's
acceptance criteria.

An optimization without before and after numbers is not done. The skill does
not hunt for causes itself: when a measurement does not make the cause plain,
it hands the module's metric to
[diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs) and takes the fix
back once the cause is found.

## When to reach for it

Type `/optimizing-performance`, or the agent reaches for it automatically when a
task fits: the `CLAUDE.md` goal table tells it to load the skill before
discussing or changing a listed module, and
[ask-matt](https://aihero.dev/skills-ask-matt) loads it when you ask to
optimize, save CPU or RAM, or use more cores. When something got slower or uses
more CPU or RAM than before, ask-matt loads it together with diagnosing-bugs.
For a defect that is not about speed or resource use, use
[diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs) alone; to compare
design options before choosing one, use
[clarify-improvement-proposals](https://aihero.dev/skills-clarify-improvement-proposals).

## Prerequisites

The project needs a performance goal table in `CLAUDE.md`, with the line that
tells the agent to load this skill, and one baseline file per module with a
goal. When the table is missing, the skill builds it with you one module at a
time. When a baseline is missing, the skill measures it on the code before the
change.

## What blocks a merge

Every change to a module with a goal gets an acceptance row that compares the
module's metric with its baseline. A module that is clearly worse than its
baseline, or an on-time module that misses its deadline even once, stops the
delivery. The default limits live in the skill and a module can override them in
the goal table. Firmware checks run on the real device through
[validate-on-device](https://aihero.dev/skills-validate-on-device).

## It's working if

- Changes to a module with a goal show the skill on the first reply line, and
  the SPEC has an acceptance row for the module's metric.
- Every optimization reports before and after numbers from the same environment.
- A change that pushes a module over its threshold is stopped, with both numbers.
- Each module's baseline file is updated in the same commit as the code that
  changed it.

## Where it fits

A reach-for-it-anytime standalone for performance work, and a step in a new
project's discussion, where each module's goal is agreed before implementation
starts. It works beside
[diagnosing-bugs](https://aihero.dev/skills-diagnosing-bugs), because a
regression needs a cause found before it can be fixed, and beside
[validate-on-device](https://aihero.dev/skills-validate-on-device), because
firmware numbers only count when they come from the device.
[ask-matt](https://aihero.dev/skills-ask-matt) is the map of the whole set.
