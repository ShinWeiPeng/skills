#!/usr/bin/env python3
"""Capture bounded device output and judge it against one scenario: PASS, FAIL or BLOCKED."""

from __future__ import annotations

import argparse
import json
import math
import operator
import re
import socket
import sys
import time
from pathlib import Path
from typing import Any

OPS = {
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
    "==": operator.eq,
}
DEFAULT_MAX_BYTES = 4 * 1024 * 1024


# ---------------------------------------------------------------- profile


def load_profile(path: Path) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix.lower() in (".yaml", ".yml"):
        import yaml

        return yaml.safe_load(text) or {}
    return json.loads(text)


def find_scenario(profile: dict[str, Any], scenario_id: str) -> dict[str, Any]:
    for scenario in profile.get("scenarios", []):
        if scenario.get("id") == scenario_id:
            return scenario
    raise KeyError(f"scenario {scenario_id!r} is not in the profile")


# ---------------------------------------------------------------- parsing


def _value(text: str) -> Any:
    try:
        return int(text, 0)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


def parse_records(text: str) -> list[dict[str, Any]]:
    """Parse `VAL_<TYPE> key=value ...` lines; other lines are ignored."""
    records = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if not stripped.startswith("VAL_"):
            continue
        parts = stripped.split()
        record: dict[str, Any] = {"type": parts[0], "line": line_no}
        for token in parts[1:]:
            key, sep, value = token.partition("=")
            if sep:
                record[key] = _value(value)
        records.append(record)
    return records


def statistic(values: list[float], stat: str) -> float:
    if stat == "count":
        return float(len(values))
    if not values:
        return math.nan
    if stat == "max":
        return max(values)
    if stat == "min":
        return min(values)
    if stat == "mean":
        return sum(values) / len(values)
    match = re.fullmatch(r"p(\d{1,2}(?:\.\d+)?)", stat)
    if match:
        ordered = sorted(values)
        rank = max(1, math.ceil(float(match.group(1)) / 100 * len(ordered)))
        return ordered[rank - 1]
    raise ValueError(f"unknown statistic {stat!r}")


# ---------------------------------------------------------------- evaluation


def _criterion(name: str, verdict: str, detail: str) -> dict[str, str]:
    return {"criterion": name, "verdict": verdict, "detail": detail}


def evaluate(
    text: str, scenario: dict[str, Any], capture_complete: bool | None = None
) -> dict[str, Any]:
    """Judge one log. FAIL outranks BLOCKED, which outranks PASS."""
    criteria: list[dict[str, str]] = []
    records = parse_records(text)
    end_pattern = scenario.get("end_pattern")
    if capture_complete is None:
        capture_complete = bool(end_pattern and re.search(end_pattern, text)) or (
            not end_pattern and bool(text)
        )
    if not text.strip():
        criteria.append(_criterion("capture complete", "BLOCKED", "the log is empty"))
    elif capture_complete:
        criteria.append(_criterion("capture complete", "PASS", "end of session observed"))
    else:
        criteria.append(
            _criterion("capture complete", "BLOCKED", "the session end was not observed")
        )

    for pattern in scenario.get("forbid", []):
        match = re.search(pattern, text)
        criteria.append(
            _criterion(
                f"forbid {pattern}",
                "FAIL" if match else "PASS",
                f"found: {match.group(0)!r}" if match else "not found",
            )
        )

    position = 0
    for pattern in scenario.get("expect", []):
        match = re.compile(pattern).search(text, position)
        if match:
            position = match.end()
            criteria.append(_criterion(f"expect {pattern}", "PASS", "seen in order"))
        else:
            verdict = "FAIL" if capture_complete else "BLOCKED"
            criteria.append(
                _criterion(f"expect {pattern}", verdict, "not seen after the previous event")
            )

    for metric in scenario.get("metrics", []):
        name, stat = metric["name"], metric["stat"]
        label = f"metric {name} {stat} {metric['op']} {metric['value']}"
        samples = [
            float(r["value"])
            for r in records
            if r["type"] == "VAL_SAMPLE" and r.get("metric") == name and "value" in r
        ]
        aggregate = next(
            (r for r in reversed(records) if r["type"] == "VAL_STAT" and r.get("metric") == name),
            None,
        )
        if samples:
            count, actual = len(samples), statistic(samples, stat)
        elif aggregate is not None and stat in aggregate:
            count, actual = int(aggregate.get("n", 0)), float(aggregate[stat])
        else:
            criteria.append(_criterion(label, "BLOCKED", "no samples"))
            continue
        needed = int(metric.get("min_samples", 1))
        if count < needed:
            criteria.append(
                _criterion(label, "BLOCKED", f"{count} samples, {needed} needed")
            )
        elif OPS[metric["op"]](actual, float(metric["value"])):
            criteria.append(_criterion(label, "PASS", f"{stat}={actual:g} over {count} samples"))
        else:
            criteria.append(_criterion(label, "FAIL", f"{stat}={actual:g} over {count} samples"))

    if "max_dropped" in scenario:
        dropped = sum(int(r.get("count", 1)) for r in records if r["type"] == "VAL_DROP")
        limit = int(scenario["max_dropped"])
        criteria.append(
            _criterion(
                f"dropped <= {limit}",
                "PASS" if dropped <= limit else "FAIL",
                f"{dropped} records dropped",
            )
        )

    verdicts = {item["verdict"] for item in criteria}
    overall = "FAIL" if "FAIL" in verdicts else "BLOCKED" if "BLOCKED" in verdicts else "PASS"
    return {"scenario": scenario.get("id"), "verdict": overall, "criteria": criteria}


# ---------------------------------------------------------------- capture


def _ended(data: bytearray, scenario: dict[str, Any]) -> bool:
    pattern = scenario.get("end_pattern")
    if not pattern:
        return False
    return re.search(pattern, data.decode("utf-8", "ignore")) is not None


def _finish(data: bytearray, scenario: dict[str, Any], output: Path, started: float, cap: int) -> dict[str, Any]:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(bytes(data))
    capped = len(data) >= cap
    complete = _ended(data, scenario) and not capped
    reason = None
    if capped:
        reason = "capture reached max_bytes; completeness cannot be proven"
    elif not complete:
        reason = "the session end was not observed before the time limit"
    return {
        "status": "PASS" if complete else "BLOCKED",
        "complete": complete,
        "reason": reason,
        "bytes": len(data),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "output": str(output),
    }


def _read_socket(conn: socket.socket, data: bytearray, scenario, started, timeout, cap) -> None:
    conn.settimeout(0.2)
    while len(data) < cap and time.monotonic() - started < timeout:
        try:
            chunk = conn.recv(min(65536, cap - len(data)))
        except TimeoutError:
            continue
        if not chunk:
            break
        data.extend(chunk)
        if _ended(data, scenario):
            break


def capture(
    profile: dict[str, Any], scenario: dict[str, Any], output: Path, allow_reset: bool
) -> dict[str, Any]:
    transport = profile.get("transport", {})
    kind = transport.get("type")
    timeout = float(scenario.get("max_seconds", 30))
    cap = int(transport.get("max_bytes", DEFAULT_MAX_BYTES))
    data = bytearray()
    started = time.monotonic()

    if kind == "serial":
        if (transport.get("dtr") is None or transport.get("rts") is None) and not allow_reset:
            return {
                "status": "BLOCKED",
                "complete": False,
                "reason": "DTR/RTS are not set in the profile, so opening the port may reset the board; ask the user, then pass --allow-reset",
            }
        try:
            import serial
        except ImportError:
            return {"status": "BLOCKED", "complete": False, "reason": "pyserial is not installed"}
        serial_port = serial.Serial(
            port=None, baudrate=int(transport.get("baud", 115200)), timeout=0.2
        )
        if transport.get("dtr") is not None:
            serial_port.dtr = bool(transport["dtr"])
        if transport.get("rts") is not None:
            serial_port.rts = bool(transport["rts"])
        serial_port.port = transport["port"]
        serial_port.open()
        try:
            while len(data) < cap and time.monotonic() - started < timeout:
                chunk = serial_port.read(min(4096, cap - len(data)))
                if chunk:
                    data.extend(chunk)
                    if _ended(data, scenario):
                        break
        finally:
            serial_port.close()
    elif kind == "tcp-client":
        address = (str(transport.get("host", "127.0.0.1")), int(transport["port"]))
        with socket.create_connection(address, timeout=timeout) as conn:
            _read_socket(conn, data, scenario, started, timeout, cap)
    elif kind == "tcp-server":
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((str(transport.get("host", "0.0.0.0")), int(transport["port"])))
            server.listen(1)
            server.settimeout(timeout)
            conn, _ = server.accept()
            with conn:
                _read_socket(conn, data, scenario, started, timeout, cap)
    else:
        return {"status": "BLOCKED", "complete": False, "reason": f"unknown transport {kind!r}"}
    return _finish(data, scenario, Path(output), started, cap)


# ---------------------------------------------------------------- command line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("capture", "evaluate", "run"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--profile", required=True, type=Path)
        cmd.add_argument("--scenario", required=True)
        if name in ("capture", "run"):
            cmd.add_argument("--out", required=True, type=Path)
            cmd.add_argument("--allow-reset", action="store_true")
        if name == "evaluate":
            cmd.add_argument("--log", required=True, type=Path)
    args = parser.parse_args(argv)
    profile = load_profile(args.profile)
    scenario = find_scenario(profile, args.scenario)

    if args.command == "evaluate":
        result = evaluate(args.log.read_text(encoding="utf-8", errors="replace"), scenario)
    else:
        captured = capture(profile, scenario, args.out, args.allow_reset)
        if args.command == "capture" or "output" not in captured:
            result = captured
        else:
            text = Path(captured["output"]).read_text(encoding="utf-8", errors="replace")
            result = evaluate(text, scenario, captured["complete"])
            result["capture"] = captured
    print(json.dumps(result, ensure_ascii=False, indent=2))
    status = result.get("verdict", result.get("status"))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
