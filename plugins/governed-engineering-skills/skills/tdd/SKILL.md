---
name: tdd
description: Test-driven development for every code change. Use whenever code is written, a feature, a bug fix or a refactor, including firmware behind a hardware abstraction; also when the user mentions "red-green-refactor" or integration tests. Model-invoked by ask-matt after 開始執行.
---

# Test-Driven Development

TDD is the red → green loop. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after.

When exploring the codebase, read `GLOSSARY.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## Every code change, firmware included

Use this loop for every new feature, bug fix and refactor. There is no exception for hardware-bound code: put registers, interrupts, DMA, timers and peripherals behind a hardware abstraction, test the logic against a fake of that abstraction, and leave the real-hardware claims to acceptance rows marked `實機`, which `validate-on-device` checks.

The first change in a project that has no test build on the development machine, or no hardware abstraction tests can replace, builds them first. That work is part of the current SPEC and the SPEC says so.

Fake only external dependencies (hardware, network, files, clocks). Keep the module's own algorithms and state machines real.

## Test scope

A change must not break what already worked, so every change also runs existing tests. Before writing any code, ask the user which existing tests this change runs:

- **All** (always recommend this one): every feature. Features with no test get one first.
- **Key features**: the features the user ticks in the full feature list.
- **By dependency**: the features this change can reach.

Say how many tests exist today, how many features they cover, and how many tests you would add. For a refactor also say why **All** matters more: a refactor must change nothing, so what it can break is the hardest to predict. Ask once per change, write the answer into the change's SPEC, and run that scope during the loop and at delivery. Recording the answer and the evidence needs no new 開始執行.

Put the question and the feature table in the same message, so one reply settles both. An answer the user already gave for this change, such as "all" or "what you recommend", counts.

- **All**: the table shows what has a test, what will get one and what cannot be tested. After the user picks All, start without waiting for another reply.
- **Key features** and **By dependency**: the user ticks what to check and which missing tests to add, in a single reply. For Key features list every feature and mark your recommendations with the reason: used often, loses data or is unsafe when it breaks, or many features depend on it. For By dependency follow the callers of the changed code all the way up to the entry points the user actually uses, and list those by feature name. Adding a test is never required; a feature ticked without one is reported as `not checked`. What this change itself adds or edits always gets a test.

An entry point is where a user or another program starts using a feature: a command, a button, an API, a communication command, or a timer that runs the feature by itself. A feature has a test only when the test starts from its entry point and uses it the way the user does. When only the code inside is tested, or part of what the user sees is not checked, mark it `partly tested` and treat it like a feature with no test. A test with fake hardware or a fake external service counts, but mark it `not tested on real hardware`.

Add the missing tests before changing the code and make them pass: they record how each feature works today. Commit them separately from the change. When a feature cannot be tested even with a fake unless the program changes first, do not add its test: list it with the reason, and change the program for it only in a SPEC of its own.

Tests for existing features always start at the entry point, so do not ask about their seams. Write the table only in the change's SPEC, never in a long-lived project file.

When this change deliberately changes an existing behaviour, list each such behaviour in the SPEC. Change the old test's expected value first and watch it fail, then change the code until it passes. Any other existing test that fails means something broke.

## Log, events and evidence

Every feature this change adds or edits writes a log people can read, and sends events when the product has them. Follow [references/log-and-event.md](references/log-and-event.md).

Tests record their evidence while they run: what was sent, every reply, every event and every log line, each with its time. Call the Skill tool with "delivery-quality-gate" for the format, its `test-record.md`; it makes the delivery report from this record. Existing tests in the scope write it too; how they check may change for that, their expected values may not. An item without evidence never counts as passed.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before writing any test, write down the seams under test in the SPEC and confirm them with the user; confirming the SPEC confirms them. No test is written at an unconfirmed seam. You can't test everything, so agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

Ask: "What's the public interface, and which seams should we test?" Give each proposed seam a one-line note on what it catches and what it misses.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), settle it in the SPEC discussion before writing tests. Prefer deep modules: a lot of behaviour behind a small interface.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Mock drift**: a boundary mock returns, raises or writes something the real dependency never would, so the test passes against behaviour that doesn't exist. Take the mock's behaviour from an independent source of truth too: a recorded response, the dependency's docs or types, a contract test.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `code-review` skill), not the red → green implementation cycle.
