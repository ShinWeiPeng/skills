<p>
  <a href="https://www.aihero.dev/s/skills-newsletter">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skills-repo-dark_2x.png">
      <source media="(prefers-color-scheme: light)" srcset="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skill-repo-light_2x.png">
      <img alt="Skills" src="https://res.cloudinary.com/total-typescript/image/upload/v1777382277/skill-repo-light_2x.png" width="369">
    </picture>
  </a>
</p>

# Skills For Real Engineers

[![skills.sh](https://skills.sh/b/mattpocock/skills)](https://skills.sh/mattpocock/skills)

My agent skills that I use every day to do real engineering - not vibe coding.

Developing real applications is hard. Approaches like GSD, BMAD, and Spec-Kit try to help by owning the process. But while doing so, they take away your control and make bugs in the process hard to resolve.

These skills are designed to be small, easy to adapt, and composable. They work with any model. They're based on decades of engineering experience. Hack around with them. Make them your own. Enjoy.

If you want to keep up with changes to these skills, and any new ones I create, you can join ~60,000 other devs on my newsletter:

[Sign Up To The Newsletter](https://www.aihero.dev/s/skills-newsletter)

## Installation

Clone this repository, open the `governed-engineering-skills/` directory, then run the native launcher:

- Windows: double-click **`Install Governed Engineering Skills.cmd`**.
- Ubuntu, Debian, Fedora, or RHEL with GNOME, KDE Plasma, or Xfce:
  double-click **`Install Governed Engineering Skills.desktop`**. On the first
  launch, use the desktop environment's **Allow Launching** or equivalent trust
  action if prompted. The desktop entry needs `python3` to locate the installer;
  the installer opens in the configured terminal, displays its exit code, and
  waits for Enter before closing.
- Linux terminal: run **`./Install Governed Engineering Skills.sh`**.

Cinnamon, MATE, and other Freedesktop-compatible environments may also launch
the desktop entry, but are supported on a best-effort basis.

When launched by double-click, the installer asks which tool to install for:
**Codex Desktop and CLI**, **Claude Code + CLI**, or **both**. Choose without the prompt
from a terminal with `-Target codex|claude|both` on Windows
(`scripts/install-marketplace.ps1`) or `--target=codex|claude|both` on Linux.
Non-interactive runs without a target install for Codex, as before.

### Codex

For Codex, the launchers install missing Git, Node.js/npm, and a verified
minimum Codex CLI through `winget`, `apt`, or `dnf`; start device authentication
when needed; add or upgrade the `governed-engineering` Git Marketplace; and
install the Plugin in place. Existing compatible newer Codex versions are
retained. Start a new Codex task afterward so the refreshed Skills are loaded.

The Codex installer consumes the generated `marketplace-release` Codex
distribution. ChatGPT web does not provide this personal account with Git
Marketplace installation, so it is not a supported installation surface for this
Plugin.

### Claude Code

For Claude Code, the launchers install missing Git, then use the `claude` CLI
to add or update the `mattpocock` Marketplace from `ShinWeiPeng/skills` and
install the `mattpocock-skills` Plugin at user scope. If `claude` is not on
`PATH` or at `~/.local/bin/claude` (Windows: `%USERPROFILE%\.local\bin\claude.exe`),
they first install Claude Code as the current user with the
[official native installer](https://code.claude.com/docs/en/setup)
(`https://claude.ai/install.sh` on Linux, `https://claude.ai/install.ps1` on
Windows) and continue in the same run; on Linux they add `curl` when neither
`curl` nor `wget` is present. Open a new terminal afterward to type `claude`
directly. The same result by hand:

```sh
claude plugin marketplace add ShinWeiPeng/skills
claude plugin install mattpocock-skills@mattpocock --scope user
```

Update later with `claude plugin marketplace update mattpocock`. Start a new
Claude Code session afterward so the refreshed Skills are loaded.

After the Claude Code plugin is installed, the launchers check for
`discussion-picker-hook/` at the repository root, the Claude Code
reminder that sends engineering requests to ask-matt and asks for
working-backwards, ask-matt or doc-coauthoring at each new discussion. If it is
already installed they print `discussion-picker-hook is already installed:` with
the settings path; if it is missing they ask whether to install it from the same
checkout (Python 3 is needed for that step); `-NonInteractive` / `--non-interactive` runs only print a
hint. Installing with `claude plugin install` directly skips this check.

### Per-repository setup

No setup step is needed. Each project keeps its SPECs in `specs/`, and the first
change that needs device evidence writes a small `validation/on-device.yaml`.
The compatibility inventory records required agent, repository, terminal, and
device capabilities; it is not a ChatGPT web support matrix.

## Why These Skills Exist

I built these skills as a way to fix common failure modes I see with Claude Code, Codex, and other coding agents.

### #1: The Agent Didn't Do What I Want

> "No-one knows exactly what they want"
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**. The most common failure mode in software development is misalignment. You think the dev knows what you want. Then you see what they've built - and you realize it didn't understand you at all.

This is just the same in the AI age. There is a communication gap between you and the agent. The fix for this is a **grilling session** - getting the agent to ask you detailed questions about what you're building.

**The Fix** is to use:

- [`/grill-me`](./skills/productivity/grill-me/SKILL.md) - for non-code uses
- [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md) - same as [`/grill-me`](./skills/productivity/grill-me/SKILL.md), but adds more goodies (see below)

These are my most popular skills. They help you align with the agent before you get started, and think deeply about the change you're making. Use them _every_ time you want to make a change.

### #2: The Agent Is Way Too Verbose

> With a ubiquitous language, conversations among developers and expressions of the code are all derived from the same domain model.
>
> Eric Evans, [Domain-Driven-Design](https://www.amazon.co.uk/Domain-Driven-Design-Tackling-Complexity-Software/dp/0321125215)

**The Problem**: At the start of a project, devs and the people they're building the software for (the domain experts) are usually speaking different languages.

I felt the same tension with my agents. Agents are usually dropped into a project and asked to figure out the jargon as they go. So they use 20 words where 1 will do.

**The Fix** for this is a shared language. It's a document that helps agents decode the jargon used in the project.

<details>
<summary>
Example
</summary>

Here's an example [glossary](https://github.com/mattpocock/course-video-manager/blob/076a5a7a182db0fe1e62971dd7a68bcadf010f1c/GLOSSARY.md) (still named `GLOSSARY.md` at that pinned commit, from before the skills renamed the convention), from my `course-video-manager` repo. Which one is easier to read?

- **BEFORE**: "There's a problem when a lesson inside a section of a course is made 'real' (i.e. given a spot in the file system)"
- **AFTER**: "There's a problem with the materialization cascade"

This concision pays off session after session.

</details>

This is built into [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md). It's a grilling session, but that helps you build a shared language with the AI, and document hard-to-explain decisions in ADR's.

It's hard to explain how powerful this is. It might be the single coolest technique in this repo. Try it, and see.

> [!TIP]
> A shared language has many other benefits than reducing verbosity:
>
> - **Variables, functions and files are named consistently**, using the shared language
> - As a result, the **codebase is easier to navigate** for the agent
> - The agent also **spends fewer tokens on thinking**, because it has access to a more concise language

### #3: The Code Doesn't Work

> "Always take small, deliberate steps. The rate of feedback is your speed limit. Never take on a task that’s too big."
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**: Let's say that you and the agent are aligned on what to build. What happens when the agent _still_ produces crap?

It's time to look at your feedback loops. Without feedback on how the code it produces actually runs, the agent will be flying blind.

**The Fix**: You need the usual tranche of feedback loops: static types, browser access, and automated tests.

For automated tests, a red-green-refactor loop is critical. This is where the agent writes a failing test first, then fixes the test. This helps give the agent a consistent level of feedback that results in far better code.

I've built a **[`/tdd`](./skills/engineering/tdd/SKILL.md) skill** you can slot into any project. It encourages red-green-refactor and gives the agent plenty of guidance on what makes good and bad tests.

For debugging, I've also built a **[`/diagnosing-bugs`](./skills/engineering/diagnosing-bugs/SKILL.md)** skill that wraps best debugging practices into a disciplined loop, gated phase by phase.

### #4: We Built A Ball Of Mud

> "Invest in the design of the system _every day_."
>
> Kent Beck, [Extreme Programming Explained](https://www.amazon.co.uk/Extreme-Programming-Explained-Embrace-Change/dp/0321278658)

> "The best modules are deep. They allow a lot of functionality to be accessed through a simple interface."
>
> John Ousterhout, [A Philosophy Of Software Design](https://www.amazon.co.uk/Philosophy-Software-Design-2nd/dp/173210221X)

**The Problem**: Most apps built with agents are complex and hard to change. Because agents can radically speed up coding, they also accelerate software entropy. Codebases get more complex at an unprecedented rate.

**The Fix** for this is a radical new approach to AI-powered development: caring about the design of the code.

This is built in to every layer of these skills:



### Summary

Software engineering fundamentals matter more than ever. These skills are my best effort at condensing these fundamentals into repeatable practices, to help you ship the best apps of your career. Enjoy.

## Reference

User-invoked skills orchestrate explicit requests. Model-invoked skills are also
available automatically when their task fits. The fork retains automatic governed
routing for engineering work.

### Engineering

**User-invoked**

- **[retro](./skills/engineering/retro/SKILL.md)**: Conduct a retrospective on a coding session.

**Model-invoked**

- **[ask-matt](./skills/engineering/ask-matt/SKILL.md)**: Automatically route every software-engineering request, including implementation, modification, debugging, review, code explanation, tests, architecture, and deployment, to the right skill and run the delivery order after 開始執行. Model-invoked; users never need to name this skill.
- **[clarify-improvement-proposals](./skills/engineering/clarify-improvement-proposals/SKILL.md)**: Clarify every unresolved ambiguity before producing an improvement proposal, then present rendered Markdown with explicit impacts, tradeoffs, and evidence-backed validation. Use for 改善方案、改進方案、優化方案、重構方案、架構改善、設計改善、改善建議、優化建議、方案比較、方案評估、技術選型、提出建議、怎麼改比較好, and equivalent English requests to propose, compare, review, optimize, refactor, or plan improvements. Do not use for a direct copyedit, translation, or wording-only change that does not ask for a proposal or design decision. Model-invoked by ask-matt.
- **[code-review](./skills/engineering/code-review/SKILL.md)**: Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the SPEC asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants to review a branch, a PR, work-in-progress changes, or asks to "review since X".
- **[delivery-quality-gate](./skills/engineering/delivery-quality-gate/SKILL.md)**: Run the functional tests, Lint, and Typecheck gate before any code-changing delivery is reported complete, in any project and language. Use before declaring a new feature, bug fix, or refactor done; when a project has no recorded Lint or Typecheck command; or when a delivery report must list check results. Model-invoked by ask-matt after 開始執行.
- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)**: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)**: Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.
- **[explain-code-flow](./skills/engineering/explain-code-flow/SKILL.md)**: Help a developer get familiar with existing code, one reading level at a time, from the whole project down to a single branch. Use for every code-understanding request, including implicit questions such as what code does, how data reaches a driver or other sink, where state changes, or why a branch exists, even when the user does not say explain or trace. Works on any project; no architecture files are required. Keep implementation, debugging, and code-review skills primary when the user's goal is to change, diagnose, or review code.
- **[govern-modular-event-architecture](./skills/engineering/govern-modular-event-architecture/SKILL.md)**: Govern cross-language modular event architecture, production-source boundaries, named-type and runtime-state ownership, product algorithms, and hard/soft real-time scheduling analysis. Use when the agent creates, reviews, explains, improves, or refactors architecture or algorithms; changes structs, classes, enums, unions, typedefs, DTOs, schemas, runtime state, configuration, ports, events, callbacks, adapters, module boundaries, data flow, execution units, Tasks, priorities, activation rates, core allocation, generated production sources, or architecture views; or checks conformance. Enforce schema 2.2.0 with exact 2.1.0 compatibility, authoring-first L0-L3+ responsibilities, pre-code boundary/type/state/scheduling gates, Type Catalogs, dependency inversion, contracts, fail-closed C/C++ AST evidence, Algorithm Design Records, Description Views, ADR-controlled exceptions, and validation. Invoke explicitly by name (`govern-modular-event-architecture`).
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)**: Interview engineering work in a project that has docs (GLOSSARY.md, ADRs, SPECs) but no code yet, and keep the glossary and ADRs current as decisions land. Model-invoked by ask-matt; users need not name it.
- **[optimizing-performance](./skills/engineering/optimizing-performance/SKILL.md)**: Keep code within each module's performance goal (on time, save CPU, save RAM, multi-core speedup) and prove every optimization with before and after numbers, for C/C++ firmware and Python. Use before discussing a design or changing code in a module listed in the project's CLAUDE.md performance goal table; when the user asks to optimize, save CPU or RAM, or use more cores (優化、省 CPU、省 RAM、多核心); and together with diagnosing-bugs when something got slower or its CPU or RAM use went up (變慢、CPU／RAM 變高). Model-invoked by ask-matt.
- **[pr](./skills/engineering/pr/SKILL.md)**: Use when writing a commit message for Gerrit review: a short subject, a summary, before/after evidence, and whether the change is easy to undo. Model-invoked by ask-matt at the end of a delivery.
- **[prototype](./skills/engineering/prototype/SKILL.md)**: Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels right, or explore what a UI should look like.
- **[research](./skills/engineering/research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
- **[spec-governance](./skills/engineering/spec-governance/SKILL.md)**: Keep one specification file per engineering change in `specs/SPEC-####-<slug>.md`, record every answer before the next question, and change product code only after the user says 開始執行. Model-invoked by ask-matt for every modifying engineering change, discussion included.
- **[tdd](./skills/engineering/tdd/SKILL.md)**: Test-driven development for every code change. Use whenever code is written, a feature, a bug fix or a refactor, including firmware behind a hardware abstraction; also when the user mentions "red-green-refactor" or integration tests. Model-invoked by ask-matt after 開始執行.
- **[validate-on-device](./skills/engineering/validate-on-device/SKILL.md)**: Collect and judge bounded runtime evidence from a real device or a running application: firmware boot, timing, peripherals, COM or TCP capture, structured VAL_* logs and statistics, with a PASS, FAIL or BLOCKED verdict. Use for every SPEC acceptance row whose verification layer is 實機, and for Windows ETW/WPR or Linux perf evidence. Do not use for unit tests, build checks, code review or code explanation. Model-invoked by ask-matt.

### Productivity

**User-invoked**


**Model-invoked**

- **[grill-me](./skills/productivity/grill-me/SKILL.md)**: Interview a brand-new engineering project that has no code and no docs yet. Model-invoked by ask-matt; users need not name it.
- **[grilling](./skills/productivity/grilling/SKILL.md)**: Grill the user about a plan, decision, or idea one question at a time, recording every answer in the change's SPEC before the next question. Use when the user wants to stress-test their thinking, uses any 'grill' trigger phrases, or ask-matt starts a discussion about a change.
