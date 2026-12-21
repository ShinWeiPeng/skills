---
name: clarify-improvement-proposals
description: "Clarify every unresolved ambiguity before producing an improvement proposal, then present rendered Markdown with explicit impacts, tradeoffs, and evidence-backed validation. Use for 改善方案、改進方案、優化方案、重構方案、架構改善、設計改善、改善建議、優化建議、方案比較、方案評估、技術選型、提出建議、怎麼改比較好, and equivalent English requests to propose, compare, review, optimize, refactor, or plan improvements. Do not use for a direct copyedit, translation, or wording-only change that does not ask for a proposal or design decision. Model-invoked by ask-matt."
---

# Clarify Improvement Proposals

Separate discovery from recommendation. Resolve every ambiguity before treating an improvement proposal as final.

## Clarify first

1. Inspect the code, files, documentation, configuration, tests and conversation.
2. Resolve discoverable facts from evidence instead of asking the user.
3. Keep an ambiguity list covering goals, success criteria, scope, users, behaviour, constraints, compatibility, architecture, algorithm choice, data assumptions, quantitative thresholds, delivery and validation.
4. Ask about every unresolved decision through `grilling`: one question at a time, recorded in the change's SPEC before the next one. Re-check the list after each answer, because answers can raise new questions.
5. Do not produce a final proposal while a decision is unresolved.

For every choice, state why it matters, offer mutually exclusive options with their costs, and recommend one only when evidence supports it. Keep track of decisions that depend on each other.

If the user explicitly asks for a preliminary proposal, label every assumption and unresolved decision and do not present it as final.

## Screen product algorithms

Screen every product feature, not only features that already use the word algorithm. Treat a feature as algorithm-bearing when the method choice can change observable results, involves data-dependent or tunable behaviour, is constrained by compute, memory or timing, affects safety, or needs fallback behaviour.

For each algorithm-bearing feature, record the candidate methods, the selected one, its quantitative acceptance thresholds and data assumptions, and whether a prototype or benchmark is needed before choosing. A feature that is not algorithm-bearing gets a specific `not applicable` reason. The proposal is not decision-complete while any of these remain open.

## Render the final proposal

Use GitHub-flavored Markdown and include the sections that apply:

```markdown
# Improvement proposal

## Goals and success criteria
## Current state and problems
## Confirmed decisions
## Architecture impact
## Performance and resource impact
## Algorithm impact
## Recommended improvements

### Improvement 1: Descriptive name
- **Change:**
- **Expected impact:**
- **Benefits:**
- **Costs and disadvantages:**
- **Tradeoffs:**
- **Risks:**
- **Dependencies:**
- **Alternatives considered:**
- **Why this is recommended:**

## Alternatives comparison
## Implementation order
## Validation and acceptance criteria
## Remaining uncertainties
```

For every improvement, explain affected users and systems, existing behaviour and compatibility, implementation and migration cost, maintenance, performance, reliability, security, schedule, what is gained, what is given up, and the consequence of not adopting it. Name conflicting goals when no option dominates.

Never conclude `faster`, `real-time ready`, `maintainable` or `extensible` without evidence for it. Static-only or average-only evidence is an estimate, and you say so.

## Validation and acceptance criteria

Map every improvement and acceptance criterion to at least one validation row:

| Criterion | Verification layer | Method | Command or steps | Expected output | Pass condition |
|---|---|---|---|---|---|

- The verification layer is `開發機` (automated tests on the development machine, with fakes for hardware) or `實機` (on the real device through `validate-on-device`).
- Claims about timing, peripherals, interrupts, boot, power or device state are always `實機`. A host test, build or smoke run never proves them.
- Prefer focused automated tests, then integration, end-to-end, regression, build, type, lint or static checks, according to risk.
- For a statistical device criterion, state the sampling plan, maximum duration, warm-up and tolerance; never invent a universal time window.

The proposal reports expected evidence only. Delivery reports the actual commands, results and `PASS`, `FAIL` or `BLOCKED`, and nothing is complete until every required criterion has `PASS` evidence.

## After the proposal

Present the complete proposal once and ask the user to confirm it. The adopted proposal becomes the change's SPEC. Product changes wait for the SPEC to be confirmed and the user to say 開始執行.
