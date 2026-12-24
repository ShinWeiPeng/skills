## What it does

`validate-on-device` captures what a real device or running application prints, for a bounded time, and judges it against a scenario: **PASS**, **FAIL** or **BLOCKED**. A build that succeeds, or a log that looks fine, is not runtime proof.

The verdict separates "it broke" from "we could not tell". A missing event in a capture that never finished is `BLOCKED`, not `FAIL`, and `FAIL` always outranks `BLOCKED`.

## When to reach for it

The agent reaches for it automatically for every SPEC acceptance row marked `實機`, and for Windows ETW or Linux perf evidence. For logic behind a hardware abstraction, use [tdd](https://aihero.dev/skills-tdd) on the development machine instead.

## Prerequisites

A small profile in `validation/on-device.yaml`: the serial or TCP connection and one scenario per check, with the lines to expect in order and the lines to forbid (both regular expressions, so escape characters such as `(` and `.`) and the metric thresholds. The evidence is the project's own events or log. The firmware prints `VAL_SAMPLE`, `VAL_STAT` and `VAL_DROP` lines only for statistics and high-rate measurements.

## Common questions

**Will it flash or reset my board?**
Not without asking. Opening a serial port can reset some boards through DTR/RTS, so the runner refuses until the profile sets both lines or you agree.

**What happened to guided sessions and evidence bundles?**
They were removed in 0.28.0 because they made the first setup too heavy to use. The capture, the statistics and the verdict rules remain.

## It's working if

- Every timing or peripheral claim in a delivery report carries a verdict and a log link.
- A capture that stopped early reports `BLOCKED` instead of a confident pass or fail.
