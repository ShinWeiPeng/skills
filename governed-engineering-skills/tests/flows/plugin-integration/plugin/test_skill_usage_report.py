"""Contract tests for the skill usage report used to measure SPEC-0079 success."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())
SCRIPT = ROOT / "scripts" / "skill_usage_report.py"
spec = importlib.util.spec_from_file_location("skill_usage_report", SCRIPT)
assert spec is not None and spec.loader is not None
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


def tool_use(name: str, **arguments) -> dict:
    return {"type": "assistant", "timestamp": "2026-12-22T01:00:00Z",
            "message": {"content": [{"type": "tool_use", "name": name, "input": arguments}]}}


def user(text: str) -> dict:
    return {"type": "user", "timestamp": "2026-12-22T01:00:00Z", "message": {"content": text}}


class SkillUsageReportTests(unittest.TestCase):
    def write_session(self, root: Path, project: str, name: str, events: list[dict]) -> None:
        folder = root / project
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.jsonl").write_text(
            "\n".join(json.dumps(event, ensure_ascii=False) for event in events), encoding="utf-8"
        )

    def test_counts_skill_loads_per_session_and_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_session(root, "C--firmware-env-sensing", "a", [
                tool_use("Skill", skill="mattpocock-skills:ask-matt"),
                tool_use("Skill", skill="mattpocock-skills:tdd"),
                tool_use("Skill", skill="mattpocock-skills:delivery-quality-gate"),
                tool_use("Skill", skill="mattpocock-skills:code-review"),
                tool_use("Edit", file_path="src/main.c", old_string="a", new_string="b"),
            ])
            self.write_session(root, "C--firmware-env-sensing", "b", [
                tool_use("Skill", skill="mattpocock-skills:ask-matt"),
                tool_use("Write", file_path="src/new.c", content="x"),
            ])
            self.write_session(root, "C--firmware-env-sensing", "c", [
                user("the board resets, please debug this"),
                tool_use("Skill", skill="mattpocock-skills:diagnosing-bugs"),
            ])
            self.write_session(root, "C--skill-skills", "d", [
                tool_use("Skill", skill="mattpocock-skills:tdd"),
                tool_use("Edit", file_path="x.py", old_string="a", new_string="b"),
            ])
            result = report.build_report(root, since="2026-12-01", exclude=["skill-skills"])
            self.assertEqual(result["sessions"], 3)
            self.assertEqual(result["skill_sessions"]["ask-matt"], 2)
            self.assertEqual(result["skill_sessions"]["tdd"], 1)
            self.assertEqual(result["code_change_sessions"], 2)
            self.assertEqual(result["delivery_coverage"]["tdd"], 0.5)
            self.assertEqual(result["delivery_coverage"]["code-review"], 0.5)
            self.assertFalse(result["delivery_target_met"])
            self.assertEqual(result["debug_sessions"], 1)
            self.assertEqual(result["debug_sessions_with_diagnosing_bugs"], 1)

    def test_since_filter_skips_older_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = tool_use("Skill", skill="tdd")
            old["timestamp"] = "2026-11-01T00:00:00Z"
            self.write_session(root, "C--firmware", "old", [old])
            result = report.build_report(root, since="2026-12-01", exclude=[])
            self.assertEqual(result["sessions"], 0)

    def test_specs_writes_do_not_count_as_code_changes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_session(root, "C--firmware", "s", [
                tool_use("Write", file_path="specs/SPEC-0001-x.md", content="x"),
            ])
            result = report.build_report(root, since="2026-12-01", exclude=[])
            self.assertEqual(result["code_change_sessions"], 0)


if __name__ == "__main__":
    unittest.main()
