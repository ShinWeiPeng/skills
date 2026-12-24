---
name: validate-on-device
description: "Collect and judge bounded runtime evidence from a real device or a running application: firmware boot, timing, peripherals, COM or TCP capture, structured VAL_* logs and statistics, with a PASS, FAIL or BLOCKED verdict. Use for every SPEC acceptance row whose verification layer is 實機, and for Windows ETW/WPR or Linux perf evidence. Do not use for unit tests, build checks, code review or code explanation. Model-invoked by ask-matt."
---

# Validate On Device

A build that succeeds or a log excerpt that looks fine is not runtime proof. Capture the device's own output for a bounded time, then let the runner judge it against the scenario.

## Safety first

- Ask the user before flashing, resetting, erasing, writing calibration, driving actuators, or opening a serial port whose DTR/RTS lines may reset the board. The runner refuses a serial capture when the profile does not set `dtr` and `rts`, until the user agrees and you pass `--allow-reset`.
- Never scan networks, change firewalls, install drivers, or elevate privileges on your own.
- Every capture is bounded by a time limit and a byte limit.

## The profile

Keep the scenarios in `validation/on-device.yaml` (or `.json`) in the project. The first time a project needs device evidence, write a small one with the user:

```yaml
transport:
  type: serial          # serial | tcp-client | tcp-server
  port: COM5            # or host: 192.168.1.20 with port: 5000 for TCP
  baud: 115200
  dtr: false            # set both to avoid resetting the board on open
  rts: false
scenarios:
  - id: boot
    max_seconds: 10
    end_pattern: "VAL_SESSION_END"
    expect: ["VAL_EVENT name=boot_ok", "VAL_EVENT name=sensor_ready"]   # in this order
    forbid: ["panic", "WDT reset"]
    metrics:
      - {name: latency_us, stat: p99, op: "<=", value: 400, min_samples: 1000}
    max_dropped: 0
```

`expect` and `forbid` are regular expressions that match any text, so the product's normal output is evidence. Escape characters such as `(`, `.` and `+` in a plain line: `"Warning: 0003\\(reason=2\\)"`. Without that, a `forbid` pattern can miss the line it should catch. Use the project's own events when it has them, and also expect the new and edited log lines. When it has no events, use its log. Expect the level and the text, in order. A device also prints background lines, so extra lines are not a failure; list Warning and Error lines you did not expect in the report.

Keep `VAL_` lines for statistics and high-rate measurements. The firmware prints them as lines starting with `VAL_`: `VAL_EVENT name=...` for a moment that has no event or log line, `VAL_SAMPLE metric=... value=...` for raw samples, `VAL_STAT metric=... n=... max=... p99=... mean=...` for statistics aggregated on the device (use this on high-frequency paths so logging does not change the timing), and `VAL_DROP count=...` when records were lost. Supported statistics are `count`, `min`, `max`, `mean` and percentiles such as `p50` or `p99`.

Test output goes in its own folder that Git ignores, for example `artifacts/validation/<scenario>-<date>/`.

## Run it

```bash
python scripts/validate_on_device.py run --profile validation/on-device.yaml --scenario boot --out artifacts/validation/boot-2026-12-21/run.log
python scripts/validate_on_device.py evaluate --profile validation/on-device.yaml --scenario boot --log <existing log>
```

`capture` only records; `evaluate` judges a log you already have, for example one the user captured and uploaded (say that the user captured it).

## Verdicts

- `PASS`: the capture is complete and every criterion passes.
- `FAIL`: a forbidden pattern appeared, an expected event is missing from a complete capture or out of order, a metric breaks its threshold, or more records were dropped than allowed.
- `BLOCKED`: the evidence cannot decide: the log is empty, the session end never arrived, a metric has fewer samples than `min_samples`, or the board could not be reached.
- `FAIL` outranks `BLOCKED`, which outranks `PASS`. A missing event in an incomplete capture is `BLOCKED`, not `FAIL`.

Report the verdict first, then each criterion with what was expected and what was observed, and link the log file.

## Choose the lowest verification layer that proves the claim

Use the lowest verification layer that can actually prove a claim, but no lower. Logic behind a hardware abstraction is proved on the development machine by `tdd`. Claims about timing, peripherals, interrupts, boot, power or device state need this skill: a host test, build or smoke run never proves them.

## Operating-system evidence

For Windows or Linux scheduler, CPU, memory, I/O or network claims, read [references/providers.md](references/providers.md) and use ETW/WPR or perf/ftrace. Application logs alone cannot prove those claims.
