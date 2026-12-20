---
name: tdd
description: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
---

## Shared discussion and execution boundary

Apply the [managed delivery contract](../implement/references/managed-delivery.md)
to all projects and subsequent turns. Keep SPEC reconciliation active while product
execution is paused. Requirement changes and option adoption are not execution
authorization. Observe routing results before dependent tools; never compose a gate
and an unconditional write. Use managed receipts and the managed patch entrypoint
for supported product edits; do not fall back to direct tools on rejection.


# Test-Driven Development

TDD is the red → green loop. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after.

Before writing a test or production code, invoke the `engineering-risk-routing` skill and follow its shared governed entry gate. Host tests cannot substitute for an R2 architecture gate or R3 runtime evidence.

The delivery workflow must invoke the `formatter-governance` skill after spec verification
and before this skill authors the first test or product source. Stop if the formatter
gate is `BLOCKED`; do not copy formatter mappings into this skill.

When exploring the codebase, read `GLOSSARY.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests prefer public seams. A module's own tests may use its controlled test-only hooks; never arbitrarily mutate private state or ship test controls in release wiring.

**Test only at pre-agreed seams.** Before writing any test, write down the seams under test and confirm them with the user. No test is written at an unconfirmed seam. You can't test everything, so agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

Ask: "What's the public interface, and which seams should we test?" Give each proposed seam a one-line note on what it catches and what it misses.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), call the Skill tool with "codebase-design" for the vocabulary. It is the shared source of the module, interface, depth, seam, adapter, leverage and locality terms, and it is a reference to consult, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Mock drift**: a boundary mock returns, raises or writes something the real dependency never would, so the test passes against behaviour that doesn't exist. Take the mock's behaviour from an independent source of truth too: a recorded response, the dependency's docs or types, a contract test.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `code-review` skill), not the red → green implementation cycle.

## Test and validation storage governance

Apply [the shared test/validation contract](../govern-modular-event-architecture/references/test-validation-architecture.md). Keep test source and support
in tests/ by Module/Flow ownership, authored validation definitions in validation/,
and generated evidence in unique immutable artifacts/ runs. specs/ only references
fixed runs. Run the whole-project layout gate for positions, roles, owners and references.
Language, dependency and isolation checks are outside layout scope; independently
required architecture or device checks retain their own completion requirements. Do not change project Git policy.

Own setup/reset/cleanup per case; shared fixtures are readonly by default. Use private support/ locally and tests/support/<capability>/ for shared assets. Verify state isolation with reorder/repeat/concurrency tests where applicable.

## Production-module verification

For a functional change, list affected production modules, public interfaces and
cases mapped to the current ACs before implementation. Execute complete production
modules through those interfaces; verify inputs/outputs, state transitions, event
order and error recovery. Fake or Replay only external dependencies and retain the
module's production algorithms and state machines. Add cross-module integration and
shared Adapter Contract tests where coordination or ports change. Reuse qualifying
existing cases instead of duplicating harnesses. Missing cases or execution evidence
keep functional completion BLOCKED.

Use verification-ladder for selected SIL/PIL/HIL/System obligations. Report module
SIL, integration/Adapter Contract, build, Web and AST/architecture separately.
