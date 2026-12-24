"""Contract tests for the lightweight validate-on-device runner."""

from __future__ import annotations

import json
import socket
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = (
    next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
    / "skills/engineering/validate-on-device"
)
sys.path.insert(0, str(ROOT / "scripts"))

import validate_on_device as vod

SCENARIO = {
    "id": "boot",
    "max_seconds": 5,
    "end_pattern": r"VAL_SESSION_END",
    "expect": [r"VAL_EVENT name=boot_ok", r"VAL_EVENT name=sensor_ready"],
    "forbid": [r"panic", r"WDT reset"],
    "metrics": [
        {"name": "latency_us", "stat": "max", "op": "<=", "value": 500, "min_samples": 3}
    ],
    "max_dropped": 0,
}

GOOD_LOG = """\
VAL_SESSION_BEGIN run=r1
boot banner
VAL_EVENT name=boot_ok
VAL_SAMPLE metric=latency_us value=120
VAL_EVENT name=sensor_ready
VAL_SAMPLE metric=latency_us value=300
VAL_SAMPLE metric=latency_us value=480
VAL_SESSION_END run=r1
"""


def verdict(log: str, scenario: dict | None = None, complete: bool | None = None) -> dict:
    return vod.evaluate(log, scenario or SCENARIO, capture_complete=complete)


class EvaluateTests(unittest.TestCase):
    def test_good_log_passes(self) -> None:
        result = verdict(GOOD_LOG)
        self.assertEqual(result["verdict"], "PASS", result)

    def test_forbidden_pattern_fails(self) -> None:
        result = verdict(GOOD_LOG.replace("boot banner", "Guru Meditation panic"))
        self.assertEqual(result["verdict"], "FAIL")

    def test_expected_events_must_appear_in_order(self) -> None:
        swapped = GOOD_LOG.replace("name=boot_ok", "name=TMP").replace(
            "name=sensor_ready", "name=boot_ok"
        ).replace("name=TMP", "name=sensor_ready")
        self.assertEqual(verdict(swapped)["verdict"], "FAIL")

    def test_metric_threshold_violation_fails(self) -> None:
        result = verdict(GOOD_LOG.replace("value=480", "value=900"))
        self.assertEqual(result["verdict"], "FAIL")

    def test_too_few_samples_is_blocked_not_failed(self) -> None:
        log = GOOD_LOG.replace("VAL_SAMPLE metric=latency_us value=480\n", "")
        self.assertEqual(verdict(log)["verdict"], "BLOCKED")

    def test_dropped_records_fail_when_over_limit(self) -> None:
        log = GOOD_LOG.replace("VAL_SESSION_END", "VAL_DROP count=2\nVAL_SESSION_END")
        self.assertEqual(verdict(log)["verdict"], "FAIL")

    def test_missing_end_marker_is_blocked(self) -> None:
        log = GOOD_LOG.replace("VAL_SESSION_END run=r1\n", "")
        self.assertEqual(verdict(log)["verdict"], "BLOCKED")

    def test_missing_event_in_incomplete_capture_is_blocked(self) -> None:
        log = "VAL_SESSION_BEGIN run=r1\nVAL_EVENT name=boot_ok\n"
        self.assertEqual(verdict(log)["verdict"], "BLOCKED")

    def test_fail_outranks_blocked(self) -> None:
        log = "VAL_SESSION_BEGIN run=r1\npanic\n"
        self.assertEqual(verdict(log)["verdict"], "FAIL")

    def test_empty_log_is_blocked(self) -> None:
        self.assertEqual(verdict("")["verdict"], "BLOCKED")

    def test_plain_log_and_event_lines_can_be_judged(self) -> None:
        # SPEC-0083 AC-029
        log = "12 Info: Boot OK\n40 Warning: Save rejected, needs MANUAL mode\nEVT 0003 reason=1\nEND\n"
        scenario = {
            "id": "save",
            "end_pattern": "END",
            "expect": ["Warning: Save rejected, needs MANUAL mode", "EVT 0003 reason=1"],
        }
        self.assertEqual(verdict(log, scenario)["verdict"], "PASS")
        wrong = log.replace("Save rejected", "Save accepted")
        self.assertEqual(verdict(wrong, scenario)["verdict"], "FAIL")

    def test_every_criterion_is_reported(self) -> None:
        names = [item["criterion"] for item in verdict(GOOD_LOG)["criteria"]]
        for expected in ("capture complete", "forbid", "expect", "metric latency_us max", "dropped"):
            self.assertTrue(any(expected in name for name in names), names)


class StatisticTests(unittest.TestCase):
    def test_statistics(self) -> None:
        values = [float(v) for v in range(1, 101)]
        self.assertEqual(vod.statistic(values, "max"), 100)
        self.assertEqual(vod.statistic(values, "min"), 1)
        self.assertEqual(vod.statistic(values, "count"), 100)
        self.assertAlmostEqual(vod.statistic(values, "mean"), 50.5)
        self.assertEqual(vod.statistic(values, "p50"), 50)
        self.assertEqual(vod.statistic(values, "p99"), 99)

    def test_device_side_aggregate_is_accepted(self) -> None:
        log = (
            "VAL_SESSION_BEGIN run=r1\nVAL_EVENT name=boot_ok\nVAL_EVENT name=sensor_ready\n"
            "VAL_STAT metric=latency_us n=5000 max=450 p99=300 mean=120\nVAL_SESSION_END run=r1\n"
        )
        scenario = dict(SCENARIO)
        scenario["metrics"] = [
            {"name": "latency_us", "stat": "p99", "op": "<=", "value": 400, "min_samples": 1000}
        ]
        self.assertEqual(vod.evaluate(log, scenario)["verdict"], "PASS")


class ProfileTests(unittest.TestCase):
    def test_load_profile_and_find_scenario(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "on-device.json"
            path.write_text(
                json.dumps({"transport": {"type": "tcp-client", "port": 1}, "scenarios": [SCENARIO]}),
                encoding="utf-8",
            )
            profile = vod.load_profile(path)
            self.assertEqual(vod.find_scenario(profile, "boot")["id"], "boot")
            with self.assertRaises(KeyError):
                vod.find_scenario(profile, "missing")

    def test_serial_without_known_dtr_rts_needs_reset_approval(self) -> None:
        profile = {"transport": {"type": "serial", "port": "COM9"}, "scenarios": [SCENARIO]}
        result = vod.capture(profile, SCENARIO, Path("unused.log"), allow_reset=False)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("reset", result["reason"])


class TcpCaptureTests(unittest.TestCase):
    def test_tcp_client_capture_stops_at_end_marker(self) -> None:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]

        def serve() -> None:
            conn, _ = server.accept()
            with conn:
                conn.sendall(GOOD_LOG.encode("utf-8"))
                threading.Event().wait(0.5)

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        profile = {"transport": {"type": "tcp-client", "host": "127.0.0.1", "port": port}}
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "run.log"
            result = vod.capture(profile, SCENARIO, out, allow_reset=False)
            self.assertTrue(result["complete"], result)
            self.assertEqual(out.read_text(encoding="utf-8"), GOOD_LOG)
            self.assertEqual(
                vod.evaluate(out.read_text(encoding="utf-8"), SCENARIO, result["complete"])["verdict"],
                "PASS",
            )
        thread.join(2)
        server.close()


class SkillTextTests(unittest.TestCase):
    def test_skill_keeps_safety_and_layer_rules(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for phrase in (
            "before flashing",
            "PASS",
            "FAIL",
            "BLOCKED",
            "lowest verification layer",
            "never proves",
            "references/providers.md",
        ):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
