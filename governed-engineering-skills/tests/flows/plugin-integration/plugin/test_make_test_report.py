"""Behaviour tests for the shared HTML delivery-report program (SPEC-0083)."""

from __future__ import annotations

import contextlib
import html
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parents[4]
SKILL = ROOT / "skills" / "engineering" / "delivery-quality-gate"
SCRIPT = SKILL / "scripts" / "make_test_report.py"
FORMAT_GUIDE = SKILL / "references" / "test-record.md"

spec = importlib.util.spec_from_file_location("make_test_report", SCRIPT)
assert spec is not None and spec.loader is not None
make_test_report = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = make_test_report  # dataclasses look their module up here
spec.loader.exec_module(make_test_report)

Row = dict[str, Any]
OLD_PAGE = '<meta name="generator" content="make_test_report">可以交付'


def case_row(test_id: str, **fields: Any) -> Row:
    row = {
        "type": "test",
        "id": test_id,
        "feature": "Start pump",
        "name": f"Test {test_id}",
        "purpose": "Pump stays off when the tank is empty.",
        "method": "Set the level to 8 %, send START 50.",
        "change": True,
    }
    return row | fields


def step(test_id: str, kind: str, text: str, time_ms: int = 100, **fields: Any) -> Row:
    return {
        "type": "step",
        "test": test_id,
        "time_ms": time_ms,
        "kind": kind,
        "text": text,
    } | fields


def check(test_id: str, item: str, expected: Any, **fields: Any) -> Row:
    return {"type": "check", "test": test_id, "item": item, "expected": expected} | fields


LOG_LINE = "START 50 rejected, water level 8% is below 10%; refill the tank"


def passing_record() -> list[Row]:
    return [
        case_row("low-water"),
        step("low-water", "sent", "START 50"),
        step("low-water", "reply", "NG", 110),
        step(
            "low-water", "event", "0003 reason=2", 110, level="Warning", meaning="Command rejected"
        ),
        step("low-water", "log", LOG_LINE, 110, level="Warning"),
        check("low-water", "Reply", "NG", actual="NG"),
        check("low-water", "Events", ["Warning: 0003 reason=2"], kind="event"),
        check("low-water", "Log", [f"Warning: {LOG_LINE}"], kind="log"),
        case_row("stop", feature="Stop pump", change=False),
        step("stop", "sent", "STOP"),
        step("stop", "reply", "OK", 105),
        check("stop", "Reply", "OK", actual="OK"),
        {"type": "end"},
    ]


def delivery() -> Row:
    return {
        "title": "Refuse START when the tank is empty",
        "version": "Pump controller, commit 1234567",
        "date": "2026-12-24",
        "spec": "SPEC-0001",
        "change_summary": "START is refused below 10 % water.",
        "scope": "key features",
        "tests_not_run": ["test_settings", "test_language"],
        "answers": [["Existing warnings", "Clean the changed files only"]],
        "features": [
            {"name": "Start pump", "simulated": True},
            {"name": "Stop pump", "simulated": True},
            {"name": "Read level", "status": "not checked", "note": "User chose no test."},
        ],
        "changed_tests": ["START at 9 %: OK before, NG now"],
        "checks": [
            {"name": "Functional tests", "command": "make test", "result": "PASS"},
            {"name": "Lint", "command": "make lint", "result": "PASS"},
            {"name": "Typecheck", "command": "make typecheck", "result": "PASS"},
            {"name": "Format", "command": "make format", "result": "PASS"},
        ],
        "device": [],
        "terms": [["NG", "The command was refused"]],
        "environment": [["Test computer", "Linux, gcc 13"]],
        "limits": ["The pump motor is simulated."],
        "rerun": ["make test"],
    }


def visible_text(page: str) -> str:
    page = re.sub(r"(?s)<style.*?</style>", "", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


class Outcome:
    def __init__(self, code: int, stdout: str, stderr: str, folder: Path) -> None:
        self.code = code
        self.stdout = stdout
        self.stderr = stderr
        self.pages = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("**/*.html")}

    @property
    def page(self) -> str:
        return self.pages["index.html"]

    @property
    def text(self) -> str:
        return visible_text(self.page)


class MakeTestReportTests(unittest.TestCase):
    def report(
        self,
        record: list[Row] | str | None = None,
        data: Row | None = None,
        before: list[Row] | None = None,
        options: tuple[str, ...] = (),
        old_pages: tuple[str, ...] = (),
        own_page: str = "",
        command_line: bool = False,
    ) -> Outcome:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)

            def write(file: str, rows: list[Row] | str) -> Path:
                text = rows if isinstance(rows, str) else "\n".join(map(json.dumps, rows)) + "\n"
                (folder / file).write_text(text, encoding="utf-8")
                return folder / file

            command = ["--record", str(write("record.jsonl", record or passing_record()))]
            command += ["--delivery", str(write("delivery.json", json.dumps(data or delivery())))]
            if before is not None:
                command += ["--before", str(write("before.jsonl", before))]
            (folder / "out").mkdir()
            for old_page in old_pages:
                content = "mine" if old_page.startswith("detail-mine") else OLD_PAGE
                (folder / "out" / old_page).write_text(content, encoding="utf-8")
            if own_page:
                (folder / "out" / own_page).write_text("mine", encoding="utf-8")
            command += ["--out", str(folder / "out"), *options]
            if command_line:
                done = subprocess.run(
                    [sys.executable, str(SCRIPT), *command], capture_output=True, check=False
                )
                code, stdout, stderr = done.returncode, done.stdout, done.stderr
            else:
                raw = io.BytesIO(), io.BytesIO()
                out, err = (io.TextIOWrapper(buffer, encoding="cp1252") for buffer in raw)
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = make_test_report.main(command)
                out.flush()
                err.flush()
                stdout, stderr = raw[0].getvalue(), raw[1].getvalue()
            return Outcome(code, stdout.decode("utf-8"), stderr.decode("utf-8"), folder / "out")

    def assert_refused(self, outcome: Outcome, *reasons: str) -> None:
        self.assertEqual(outcome.code, 2, outcome.stdout + outcome.stderr)
        self.assertEqual(outcome.pages, {})
        for reason in reasons:
            self.assertIn(reason, outcome.stderr)

    def test_everything_passes(self) -> None:
        result = self.report(command_line=True)
        self.assertEqual(result.code, 0, result.stderr)
        self.assertIn("可以交付", result.text)
        self.assertNotIn("不能交付", result.text)
        headings = re.findall(r"<h2[^>]*>(.*?)</h2>", result.page)
        self.assertEqual(
            headings,
            [
                "一、整體測試結果",
                "二、這次的修改",
                "三、其他功能",
                "四、程式檢查",
                "附錄 A 名詞",
                "附錄 B 測試環境",
                "附錄 C 怎麼再跑一次",
            ],
        )

    def test_evidence_shows_time_level_and_meaning(self) -> None:
        text = self.report().text
        self.assertIn("110 0003 reason=2 Warning Command rejected", text)
        self.assertIn(f"110 {LOG_LINE} Warning", text)
        self.assertIn("100 送出 START 50 110 回覆 NG", text)

    def test_overview_counts_the_received_lines(self) -> None:
        text = self.report().text
        self.assertIn("功能 結果 測試數 收到的 event 收到的 log 說明", text)
        self.assertIn("Start pump 通過 1 1 1", text)
        self.assertIn("Stop pump 通過 1 0 0", text)
        self.assertIn("NG The command was refused", text)

    def test_reply_lists_what_ran_and_the_delivery_answers(self) -> None:
        result = self.report()
        for text in (result.text, result.stdout):
            self.assertIn("實際跑的測試：2 個（Start pump 1 個、Stop pump 1 個）", text)
            self.assertIn("Existing warnings：Clean the changed files only", text)

    def test_a_feature_outside_the_scope_counts_as_not_checked(self) -> None:
        data = delivery()
        data["features"][2]["status"] = "not selected"
        result = self.report(data=data)
        self.assertIn("沒有檢查到的功能：1 個（Read level）", result.text)
        self.assertIn("Read level：沒有勾選。User chose no test.", result.stdout)

    def test_a_partly_tested_feature_is_not_a_passed_feature(self) -> None:
        data = delivery()
        data["features"][1] |= {"status": "partly tested", "note": "Only the inner code."}
        result = self.report(data=data)
        self.assertIn("沒有檢查到的功能：2 個（Stop pump、Read level）", result.text)
        self.assertIn("Stop pump 只測到一部分", result.text)
        self.assertIn("Stop pump：只測到一部分。Only the inner code.", result.stdout)
        data["features"][1]["status"] = "not checked"
        self.assert_refused(self.report(data=data), "Stop pump")

    def test_scope_all_leaves_nothing_out(self) -> None:
        data = delivery()
        data["scope"] = "all"
        self.assert_refused(self.report(data=data), "tests_not_run")
        data["tests_not_run"] = []
        self.assertEqual(self.report(data=data).code, 0)
        data["features"][2]["status"] = "not selected"
        self.assert_refused(self.report(data=data), "Read level")

    def test_a_value_that_was_never_received_is_no_evidence(self) -> None:
        for received, actual in (
            ("ERROR disk full", "OK"),
            ("NOT OK", "OK"),
            ("NG", ""),
            ("a\nb", "b\na"),
            ("a\nb\nc", "a\nc"),
            ("a\n\nb", ""),
            ("LEVEL 100", 0),
            ("Temperature -5", 5),
            ("Error 0x15", 0),
            ("1,234", 234),
            ("version 1.2.3", 1.2),
            ("done", True),
            ("1", True),
            ("commit 12e4567890123456789012345", 3),
        ):
            with self.subTest(received=received, actual=actual):
                text = self.report(self.received(received, actual)).text
                self.assertIn("還不能算完成", text)
                self.assertIn("Reply 的實際值不在收到的記錄裡", text)

    def test_a_value_is_found_in_the_ways_programs_write_it(self) -> None:
        for received, actual in (
            ("LEVEL 40", 40),
            ("reason=2", 2),
            ("Exit code -1", -1),
            ("took 4ms", 4),
            ("1,234,567 rows", 1234567),
            ("Error 0x1F", 31),
            (".5", 0.5),
            ("1e-05", 0.00001),
            ("ready=true", True),
            ("a\nb\nc", "b\nc"),
            ('{\n  "a": 1\n}', '  "a": 1'),
            ("溫度40度", 40),
            ("錯誤代碼-1", -1),
            ("狀態true", True),
            ("Usage: speed <1..5>", "Usage: speed <1..5>"),
        ):
            with self.subTest(received=received):
                self.assertIn("可以交付", self.report(self.received(received, actual)).text)

    def received(self, text: str, actual: Any) -> list[Row]:
        record = passing_record()
        record[10]["text"] = text
        record[11] |= {"expected": actual, "actual": actual}
        return record

    def test_a_silent_channel_is_compared_like_any_other(self) -> None:
        record = passing_record()
        record[3]["channel"] = "UART"
        record[6]["channel"] = "UART"
        silent = check("low-water", "CAN", [], kind="event", channel="CAN")
        self.assertIn("可以交付", self.report([*record[:7], silent, *record[7:]]).text)
        lost = silent | {"expected": ["Info: 11"]}
        text = self.report([*record[:7], lost, *record[7:]]).text
        self.assertIn("不能交付", text)
        self.assertIn("沒有事件（收到的通道：UART）", text)

    def test_a_wrong_channel_name_does_not_pass(self) -> None:
        for wrong in ({}, {"channel": "UARTT"}):
            with self.subTest(wrong=wrong):
                record = passing_record()
                record[3]["channel"] = "UART"
                record[6] |= {"expected": []} | wrong
                text = self.report(record).text
                self.assertIn("還不能算完成", text)
                self.assertIn("event：UART 有 1 筆沒有比對", text)
        record = passing_record()
        record.insert(
            -2, step("stop", "event", "1", 120, level="Info", meaning="On", channel="CAN")
        )
        record.insert(-1, check("stop", "Events", [], kind="event"))
        self.assertIn("event：CAN 有 1 筆沒有比對", self.report(record).text)

    def test_text_that_looks_like_a_range_is_still_text(self) -> None:
        for text in ("Range <0..100> exceeded", "Loading <step 1...>", "diff <1.0...2.0>"):
            with self.subTest(text=text):
                record = passing_record()
                record[4]["text"] = text
                record[7]["expected"] = [f"Warning: {text}"]
                self.assertIn("可以交付", self.report(record).text)

    def test_a_broken_range_is_refused(self) -> None:
        for text in ("<20 .. 25>", "<25..20>", "<0..+5>"):
            with self.subTest(text=text):
                record = passing_record()
                record[7]["expected"] = [f"Warning: Water {text} C"]
                self.assert_refused(self.report(record), "line 8", text)
        record = passing_record()
        record[11]["expected"] = "Took <20..25> ms"
        self.assert_refused(self.report(record), "line 12", "`min` and `max`")

    def test_changing_values_in_a_line_use_a_range(self) -> None:
        for value, verdict in (
            ("23.7", "可以交付"),
            ("19", "不能交付"),
            ("26", "不能交付"),
            ("warm", "不能交付"),
        ):
            with self.subTest(value=value):
                record = passing_record()
                record[4]["text"] = f"Water (tank 1) {value} C, valve 2 open"
                record[7]["expected"] = ["Warning: Water (tank 1) <20..25.5> C, valve 2 open"]
                self.assertIn(verdict, self.report(record).text)

    def test_events_that_no_check_compares_are_marked(self) -> None:
        record = passing_record()
        del record[6]
        text = self.report(record).text
        self.assertIn("還不能算完成", text)
        self.assertIn("event（1 筆，沒有比對）", text)
        self.assertIn("log（1 筆）", text)

    def test_empty_value_is_written_out(self) -> None:
        record = passing_record()
        record[10]["text"] = ""
        record[11] |= {"expected": "", "actual": ""}
        self.assertIn("Reply （空白） （空白） 通過", self.report(record).text)

    def test_no_event_is_written_out(self) -> None:
        record = passing_record()
        record.insert(-1, check("stop", "Events", [], kind="event"))
        self.assertIn("沒有事件，與預期相同", self.report(record).text)

    def test_line_checks_show_the_counts_and_the_meaning(self) -> None:
        record = passing_record()
        record.insert(5, step("low-water", "log", "Another line", 120, level="Info"))
        text = self.report(record).text
        self.assertIn("1 筆： Warning: 0003 reason=2（Command rejected）", text)
        self.assertIn(f"2 筆： Warning: {LOG_LINE} Info: Another line 未通過", text)

    def test_what_was_not_checked_is_counted(self) -> None:
        result = self.report()
        for text in (result.text, result.stdout):
            with self.subTest(text=text[:20]):
                self.assertIn("沒有跑的測試：2 個（test_settings、test_language）", text)
                self.assertIn("沒有檢查到的功能：1 個", text)
        self.assertIn("Read level", result.text)
        self.assertIn("User chose no test.", result.text)
        self.assertIn("沒有在真的硬體上測過", result.text)
        self.assertIn("START at 9 %: OK before, NG now", result.text)

    def test_wrong_reply_fails(self) -> None:
        record = passing_record()
        record[5]["actual"] = "OK"
        result = self.report(record)
        self.assertEqual(result.code, 0, result.stderr)
        self.assertIn("不能交付", result.text)
        self.assertIn("未通過", result.text)
        self.assertRegex(result.stdout, r"Functional tests.*FAIL")

    def test_wrong_log_text_with_the_same_values_fails(self) -> None:
        record = passing_record()
        record[4]["text"] = LOG_LINE.replace("rejected", "accepted")
        self.assertIn("不能交付", self.report(record).text)

    def test_wrong_level_fails(self) -> None:
        record = passing_record()
        record[3]["level"] = "Info"
        self.assertIn("不能交付", self.report(record).text)

    def test_one_line_too_many_or_too_few_fails(self) -> None:
        extra = passing_record()
        extra.insert(5, step("low-water", "log", "Another line", 120, level="Info"))
        missing = passing_record()
        del missing[4]
        for record in (extra, missing):
            with self.subTest(lines=len(record)):
                self.assertIn("不能交付", self.report(record).text)

    def test_wrong_order_fails(self) -> None:
        record = passing_record()
        record.insert(5, step("low-water", "log", "Second", 120, level="Info"))
        record[8]["expected"] = ["Info: Second", f"Warning: {LOG_LINE}"]
        self.assertIn("不能交付", self.report(record).text)

    def test_channels_are_compared_separately(self) -> None:
        record = passing_record()
        record[3]["channel"] = "UART"
        record.insert(
            4, step("low-water", "event", "11", 110, level="Info", meaning="On", channel="CAN")
        )
        record[7] |= {"channel": "UART"}
        record.insert(8, check("low-water", "CAN", ["Info: 11"], kind="event", channel="CAN"))
        self.assertIn("可以交付", self.report(record).text)

    def test_a_record_cannot_declare_itself_passed(self) -> None:
        record = passing_record()
        record[5] |= {"actual": "OK", "result": "PASS"}
        self.assert_refused(self.report(record), "result")

    def test_an_event_check_cannot_supply_its_own_actual(self) -> None:
        record = passing_record()
        record[6]["actual"] = ["Warning: 0003 reason=2"]
        self.assert_refused(self.report(record), "actual")

    def test_a_test_without_evidence_does_not_pass(self) -> None:
        without_reply = [r for r in passing_record() if r.get("text") != "OK"]
        without_check = passing_record()
        del without_check[-2]
        only_sent = passing_record()
        del only_sent[10]
        only_sent[10] = check("stop", "Events", [], kind="event")
        echo = passing_record()
        echo[9]["text"] = "OK"
        echo[10]["text"] = "done"
        for record in (without_reply, without_check, only_sent, echo):
            with self.subTest(rows=len(record)):
                result = self.report(record)
                self.assertIn("沒有證據", result.text)
                self.assertIn("還不能算完成", result.text)
                self.assertNotIn("可以交付", result.text)

    def test_measured_value_is_compared_with_a_range(self) -> None:
        for actual, verdict in ((25.5, "可以交付"), (24.5, "可以交付"), (25.6, "不能交付")):
            with self.subTest(actual=actual):
                record = passing_record()
                row = check("stop", "Temperature", None, min=24.5, max=25.5, unit="°C")
                del row["expected"]
                record.insert(-1, step("stop", "reply", f"Temperature {actual} °C"))
                record.insert(-1, row | {"actual": actual})
                text = self.report(record).text
                self.assertIn(verdict, text)
                self.assertIn("24.5 到 25.5 °C", text)

    def test_not_a_number_is_never_in_range(self) -> None:
        record = passing_record()
        row = check("stop", "Temperature", None, min=24.5, max=25.5)
        del row["expected"]
        record.insert(-1, row | {"actual": float("nan")})
        self.assertNotIn("可以交付", self.report(record).text)

    def test_interrupted_run_is_refused(self) -> None:
        self.assert_refused(self.report(passing_record()[:-1]), "end")

    def test_broken_input_is_refused_with_the_place(self) -> None:
        lines = [json.dumps(row) for row in passing_record()]
        lines[2] = lines[2][:-4]
        self.assert_refused(self.report("\n".join(lines)), "record.jsonl", "3")
        missing = passing_record()
        del missing[1]["time_ms"]
        self.assert_refused(self.report(missing), "time_ms", "2")
        unknown = passing_record()
        unknown[1]["test"] = "nobody"
        self.assert_refused(self.report(unknown), "nobody")
        self.assert_refused(self.report("[1]\n"), "line 1")
        late = passing_record()
        late.append(step("stop", "reply", "OK"))
        self.assert_refused(self.report(late), "line 14")
        twice = passing_record()
        twice.insert(-1, dict(twice[-2]))
        self.assert_refused(self.report(twice), "line 13")
        for index, field, value in (
            (2, "text", 5),
            (2, "time_ms", True),
            (3, "channel", ["UART"]),
            (5, "item", ["Reply"]),
            (5, "actual", None),
            (5, "actual", ["NG"]),
            (6, "expected", [3]),
        ):
            with self.subTest(field=field, value=value):
                odd = passing_record()
                odd[index][field] = value
                self.assert_refused(self.report(odd), f"line {index + 1}", field)
        for text in ("1" * 5000, "[" * 200_000):
            with self.subTest(text=text[:2]):
                self.assert_refused(self.report(text), "line 1")
        repeated = passing_record()
        repeated[8]["id"] = "low-water"
        self.assert_refused(self.report(repeated), "low-water")

    def test_event_and_log_need_a_known_place_for_their_level(self) -> None:
        record = passing_record()
        del record[4]["level"]
        self.assert_refused(self.report(record), "level")
        record = passing_record()
        del record[3]["meaning"]
        self.assert_refused(self.report(record), "meaning")

    def test_delivery_data_must_be_complete(self) -> None:
        no_lint = delivery()
        del no_lint["checks"][1]
        self.assert_refused(self.report(data=no_lint), "Lint")
        unlisted = delivery()
        del unlisted["features"][1]
        self.assert_refused(self.report(data=unlisted), "Stop pump")
        unexplained = delivery()
        del unexplained["features"][2]["status"]
        self.assert_refused(self.report(data=unexplained), "Read level")
        odd = delivery()
        odd["features"].append(7)
        self.assert_refused(self.report(data=odd), "features")
        for field, value in (("command", ""), ("result", ["PASS"])):
            with self.subTest(field=field):
                data = delivery()
                data["checks"][1][field] = value
                self.assert_refused(self.report(data=data), field)
        twice = delivery()
        twice["checks"].insert(0, twice["checks"][1] | {"result": "FAIL", "note": "3 errors"})
        self.assert_refused(self.report(data=twice), "Lint", "twice")
        double = delivery()
        double["features"].append(dict(double["features"][0]))
        self.assert_refused(self.report(data=double), "Start pump")
        no_count = delivery()
        del no_count["tests_not_run"]
        self.assert_refused(self.report(data=no_count), "tests_not_run")

    def test_a_failed_or_blocked_program_check_stops_delivery(self) -> None:
        for result, verdict in (("FAIL", "不能交付"), ("BLOCKED", "還不能算完成")):
            with self.subTest(result=result):
                data = delivery()
                data["checks"][1] |= {"result": result, "note": "cppcheck is missing"}
                report = self.report(data=data)
                self.assertIn(verdict, report.text)
                self.assertIn("cppcheck is missing", report.text)
                self.assertIn(f"Lint {result}：cppcheck is missing", report.stdout)
                del data["checks"][1]["note"]
                self.assert_refused(self.report(data=data), "note")

    def test_device_rows_left_open_mean_not_complete(self) -> None:
        data = delivery()
        data["device"] = [{"id": "AC-008", "item": "Real tank below 10 %", "result": "not run"}]
        result = self.report(data=data)
        self.assertIn("還不能算完成", result.text)
        self.assertIn("AC-008", result.text)
        self.assertIn("還不能算完成", result.stdout)
        data["device"][0]["result"] = "PASS"
        self.assert_refused(self.report(data=data), "note")
        data["device"][0]["note"] = "Refused at 9 %, see run.log"
        done = self.report(data=data)
        self.assertIn("可以交付", done.text)
        self.assertIn("Refused at 9 %, see run.log", done.stdout)
        data["device"][0]["result"] = "FAIL"
        self.assertIn("不能交付", self.report(data=data).text)

    def test_before_and_after(self) -> None:
        before = passing_record()
        before[2]["text"] = "OK"
        before[5]["actual"] = "OK"
        del before[3:5]
        text = self.report(before=before).text
        self.assertIn("檢查項目 預期 修改前 修改後", text)
        self.assertIn("Reply NG OK NG", text)
        self.assertIn(
            "另外 2 個檢查前後相同", self.report(before=passing_record()[:7] + before[-1:]).text
        )
        self.assertIn("可以交付", text)

    def test_before_shows_the_old_lines(self) -> None:
        before = passing_record()
        old = "START 50 accepted"
        before[4] |= {"text": old, "level": "Info"}
        before[7]["expected"] = [f"Info: {old}"]
        self.assertIn(
            f"1 筆： Info: {old} 1 筆： Warning: {LOG_LINE}", self.report(before=before).text
        )

    def test_intended_changes_are_always_answered(self) -> None:
        data: Row = delivery() | {"changed_tests": []}
        self.assertIn("刻意改變的原有行為 沒有。", self.report(data=data).text)

    def test_verdict_names_unchecked_features_next_to_open_device_rows(self) -> None:
        data = delivery()
        data["device"] = [{"id": "AC-008", "item": "Real tank below 10 %", "result": "not run"}]
        self.assertIn("3 個功能中有 1 個沒有檢查", self.report(data=data).stdout)

    def test_same_looking_values_of_another_type_are_told_apart(self) -> None:
        record = passing_record()
        record[10]["text"] = "40"
        record[11] |= {"expected": "40", "actual": 40}
        self.assertIn('Reply "40" 40 未通過', self.report(record).text)
        record[11]["expected"] = 40.0
        self.assertIn("可以交付", self.report(record).text)
        record[10]["text"] = "true"
        record[11] |= {"expected": 1, "actual": True}
        self.assertIn("不能交付", self.report(record).text)

    def test_command_with_a_pipe_keeps_the_table(self) -> None:
        data = delivery()
        data["checks"][1]["command"] = "make lint | tee log"
        self.assertIn(r"| Lint | `make lint \| tee log` | PASS |", self.report(data=data).stdout)

    def test_broken_text_is_shown_instead_of_crashing(self) -> None:
        record = passing_record()
        record[10]["text"] = "OK \ud800"
        result = self.report(record)
        self.assertEqual(result.code, 0, result.stderr)
        self.assertIn(r"OK \ud800", result.text)

    def test_free_text_does_not_break_the_reply(self) -> None:
        data = delivery()
        note = "3 errors\n# Title\n**結論：可以交付。**\nSTART <level>"
        data["checks"][1] |= {"result": "FAIL", "note": note, "command": "make `lint`"}
        reply = self.report(data=data).stdout
        self.assertEqual(reply.count("\n**結論"), 0)
        self.assertIn(r"3 errors # Title \*\*結論：可以交付。\*\* START &lt;level>", reply)
        self.assertIn("| Lint | `` make `lint` `` | FAIL |", reply)
        extra = {"name": "Lint (C|C++)", "command": "lint", "result": "PASS"}
        data["checks"].append(extra)
        self.assertIn(r"| Lint (C\|C++) | `lint` | PASS |", self.report(data=data).stdout)

    def test_a_page_of_someone_else_is_never_replaced(self) -> None:
        result = self.report(own_page="index.html")
        self.assertEqual(result.code, 2)
        self.assertEqual(result.pages, {"index.html": "mine"})
        self.assertIn("index.html", result.stderr)

    def test_an_old_report_that_cannot_be_removed_is_called_invalid(self) -> None:
        for record in (passing_record(), passing_record()[:-1]):
            with (
                self.subTest(rows=len(record)),
                mock.patch.object(Path, "unlink", side_effect=PermissionError("in use")),
            ):
                result = self.report(record, old_pages=("index.html",), command_line=False)
                self.assertEqual(result.code, 2)
                self.assertIn("could not be removed", result.stderr)
                self.assertIn("not from this run", result.stderr)

    def test_a_refused_run_removes_the_old_report(self) -> None:
        old = ("index.html", "detail-2-1.html")
        self.assert_refused(self.report(passing_record()[:-1], old_pages=old), "removed")

    def test_unexpected_warning_is_listed(self) -> None:
        record = passing_record()
        record.insert(-2, step("stop", "log", "Motor hot", 120, level="Warning"))
        text = self.report(record).text
        self.assertIn("沒有比對", text)
        self.assertIn("Motor hot", text)
        self.assertNotIn("可以交付", text)

    def test_any_level_that_is_not_normal_needs_a_check(self) -> None:
        for level, verdict in (
            ("warning", "還不能算完成"),
            ("ERROR", "還不能算完成"),
            ("Fatal", "還不能算完成"),
            ("錯誤", "還不能算完成"),
            ("INFO", "可以交付"),
            ("Notice", "可以交付"),
            ("debug", "可以交付"),
        ):
            with self.subTest(level=level):
                record = passing_record()
                record.insert(-2, step("stop", "log", "Motor hot", 120, level=level))
                self.assertIn(verdict, self.report(record).text)

    def test_a_change_without_a_test_is_not_complete(self) -> None:
        record = passing_record()
        for row in record:
            if row["type"] == "test":
                row["change"] = False
        result = self.report(record)
        for text in (result.text, result.stdout):
            self.assertIn("還不能算完成，沒有測試檢查這次的修改", text)

    def test_special_characters_are_shown_as_text(self) -> None:
        record = passing_record()
        for row in record:
            if row.get("text") == "OK" or row.get("actual") == "OK":
                row["text" if row["type"] == "step" else "actual"] = "<b>&{{title}}"
        record[-2]["expected"] = "<b>&{{title}}"
        result = self.report(record)
        self.assertNotIn("<b>&{{title}}", result.page)
        self.assertIn("<b>&{{title}}", result.text)
        self.assertIn("可以交付", result.text)

    def test_long_evidence_moves_to_a_detail_page(self) -> None:
        record = passing_record()
        for n in range(30):
            record.insert(-2, step("stop", "reply", f"line {n}", 200 + n))
        short = self.report(record)
        self.assertEqual(set(short.pages), {"index.html"})
        split = self.report(record, options=("--split-over", "20"))
        self.assertEqual(len(split.pages), 2)
        detail = next(name for name in split.pages if name != "index.html")
        self.assertRegex(split.page, rf'href="{detail}#[^"]+">Test stop<')
        self.assertIn('id="' + split.page.split(f"{detail}#")[1].split('"')[0], split.pages[detail])
        self.assertNotIn("line 29", split.page)
        self.assertIn("line 29", split.pages[detail])

    def test_detail_pages_of_an_earlier_run_are_removed(self) -> None:
        result = self.report(old_pages=("detail-3-1.html", "detail-mine.html", "notes.html"))
        self.assertEqual(set(result.pages), {"index.html", "detail-mine.html", "notes.html"})

    def test_page_works_offline(self) -> None:
        for url in re.findall(r"""(?:src|href)=["']([^"']+)""", self.report().page):
            self.assertTrue(url.startswith("#"), url)

    def test_format_guide_example_makes_a_report(self) -> None:
        guide = FORMAT_GUIDE.read_text(encoding="utf-8")
        record = re.search(r"(?s)```jsonl\n(.*?)```", guide)
        data = re.search(r"(?s)```json\n(.*?)```", guide)
        assert record is not None and data is not None
        result = self.report(record.group(1), json.loads(data.group(1)))
        self.assertEqual(result.code, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
