#!/usr/bin/env python3
"""Make the HTML test report of one delivery from the record its tests wrote.

The program compares expected and actual itself, so a record cannot declare that it
passed. The formats are described in references/test-record.md. Exit code 0 means the
report was written, whatever its verdict; 2 means that no report was made, and an
earlier report in the folder was removed so that nobody takes it for this one.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

TEMPLATE = Path(__file__).resolve().parent.parent / "references" / "test-report-template.html"
GENERATOR = 'content="make_test_report"'  # in the template; marks the pages this program made
NORMAL_LEVELS = ("info", "debug", "notice")  # any other level needs a check
LEVELLED = ("event", "log")  # recorded steps that carry a level and are compared as whole lines
KINDS = ("sent", "reply", *LEVELLED)
PROGRAM_CHECKS = ("Functional tests", "Lint", "Typecheck", "Format")
SCOPES = {"all": "全部", "key features": "重要功能", "by dependency": "依相依性"}
PARTLY = "partly tested"
NOT_TESTED = {
    "not checked": "沒有檢查到",
    "cannot be tested": "這次測不到",
    "not selected": "沒有勾選",
}
UNCHECKED = NOT_TESTED | {PARTLY: "只測到一部分"}
PASS, FAIL, OPEN = "PASS", "FAIL", "OPEN"  # OPEN: nothing failed, but it is not proved either
RESULT_WORDS = {PASS: "通過", FAIL: "未通過", OPEN: "沒有證據"}
RESULT_CLASS = {PASS: "pass", FAIL: "fail"}
DEVICE_WORDS = {"not run": "還沒做", "BLOCKED": "無法完成", PASS: "通過", FAIL: "未通過"}

Kinds = tuple[type, ...]
TEXT: Kinds = (str,)
NUMBER: Kinds = (int, float)
FLAG: Kinds = (bool,)
VALUE: Kinds = (str, int, float, bool)
LIST: Kinds = (list,)
KIND_WORDS = {
    TEXT: "text",
    NUMBER: "a number",
    FLAG: "true or false",
    VALUE: "text, a number, or true or false",
    LIST: "a list",
}
DIGITS = r"\d+(?:\.\d+)?"
RANGE = re.compile(rf"<(-?{DIGITS})\.\.(-?{DIGITS})>")  # a changing value in an expected line
RANGE_LIKE = re.compile(r"<[^<>]*\d\s*\.\.[^<>]*>")
NUMBER_TEXT = re.compile(
    r"(?<![A-Za-z0-9_.])(?:(?P<hex>0[xX][0-9a-fA-F]+)(?![A-Za-z0-9_])"
    r"|(?P<plain>[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d{1,3})?)(?!\d|\.\d|[xX][0-9a-fA-F]))"
)
THOUSANDS = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])")


class InputError(ValueError):
    """The record or the delivery data cannot be used; the message says where and why."""


# ------------------------------------------------------------------- input


@dataclass
class Step:
    time_ms: float
    kind: str
    text: str
    level: str = ""
    channel: str = ""
    meaning: str = ""

    @property
    def source(self) -> tuple[str, str]:
        return self.kind, self.channel

    @property
    def line(self) -> str:
        return f"{self.level}: {self.text}"


@dataclass
class Check:
    item: str
    expected: str
    actual: str
    result: str
    brief: str = ""  # shown instead of long actual lines that match


@dataclass
class Case:
    id: str
    feature: str
    name: str
    purpose: str
    method: str
    change: bool
    steps: list[Step] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    compared: set[tuple[str, str]] = field(default_factory=set)

    @property
    def sources(self) -> dict[tuple[str, str], list[Step]]:
        """The steps of every event and log channel, in the order of their first line."""
        found: dict[tuple[str, str], list[Step]] = {}
        for step in self.steps:
            if step.kind in LEVELLED:
                found.setdefault(step.source, []).append(step)
        return found

    @property
    def gaps(self) -> list[str]:
        """Why the test does not prove that it passed, even when nothing differs."""
        found = [] if self.checks else ["沒有任何檢查，所以沒有證據"]
        if all(step.kind == "sent" for step in self.steps):
            found.append("沒有收到任何內容，所以沒有證據")
        found += [f"{c.item} 的實際值不在收到的記錄裡" for c in self.checks if c.result == OPEN]
        silent = {source[0] for source in self.compared if source not in self.sources}
        for source, steps in self.sources.items():
            if source not in self.compared:
                serious = [s for s in steps if s.level.lower() not in NORMAL_LEVELS]
                shown = "、".join(f"{s.level}「{s.text}」" for s in serious[:3])
                if self.change or serious or source[0] in silent:  # maybe a wrong channel name
                    count = f"{source_name(source)} 有 {len(steps)} 筆沒有比對"
                    found.append(count + (f"，包含 {shown}" if shown else ""))
        return found

    @property
    def result(self) -> str:
        if any(check.result == FAIL for check in self.checks):
            return FAIL
        return OPEN if self.gaps else PASS


def pick(row: Any, where: str, name: str, kinds: Kinds, default: Any = None) -> Any:
    """One checked field of a JSON object. Without a default the field must be there."""
    if not isinstance(row, dict):
        raise InputError(f"{where}: must be a JSON object")
    if name not in row:
        if default is None:
            raise InputError(f"{where}: missing `{name}`")
        return default
    value = row[name]
    if not isinstance(value, kinds) or (isinstance(value, bool) and bool not in kinds):
        raise InputError(f"{where}: `{name}` must be {KIND_WORDS[kinds]}")
    return value


def choose(row: Any, where: str, name: str, allowed: Iterable[str]) -> str:
    value: str = pick(row, where, name, TEXT)
    if value not in allowed:
        raise InputError(f"{where}: `{name}` must be one of {', '.join(allowed)}")
    return value


def filled(row: Any, where: str, *names: str) -> None:
    """These texts must be there and say something."""
    for name in names:
        if not pick(row, where, name, TEXT).strip():
            raise InputError(f"{where}: `{name}` is empty")


def text_list(row: Any, where: str, name: str) -> list[str]:
    values: list[str] = pick(row, where, name, LIST)
    if not all(isinstance(value, str) for value in values):
        raise InputError(f"{where}: `{name}` must be a list of texts")
    return values


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except OSError as error:
        raise InputError(f"{path}: cannot be read ({error.strerror})") from None
    except UnicodeDecodeError:
        raise InputError(f"{path.name}: must be UTF-8") from None


def parse(text: str, where: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise InputError(f"{where}, line {error.lineno}: not valid JSON ({error.msg})") from None
    except (ValueError, RecursionError):
        raise InputError(f"{where}: a number is too long or lists are nested too deep") from None


def load_record(path: Path) -> dict[str, Case]:
    tests: dict[str, Case] = {}
    checks: list[tuple[str, Case, Any]] = []
    items: set[tuple[str, str]] = set()
    ended = False
    for number, line in enumerate(read(path).split("\n"), start=1):
        if not line.strip():
            continue
        where = f"{path.name} line {number}"
        row = parse(line, where)
        kind = choose(row, where, "type", ("test", "step", "check", "end"))
        if ended:
            raise InputError(f"{where}: nothing may follow the `end` row")
        if kind == "end":
            ended = True
            continue
        if kind == "test":
            texts = ("id", "feature", "name", "purpose", "method")
            filled(row, where, *texts)
            if row["id"] in tests:
                raise InputError(f"{where}: test id `{row['id']}` is used twice")
            change = pick(row, where, "change", FLAG)
            tests[row["id"]] = Case(**{name: row[name] for name in texts}, change=change)
            continue
        test = tests.get(pick(row, where, "test", TEXT))
        if test is None:
            raise InputError(f"{where}: no earlier test has the id `{row['test']}`")
        if kind == "step":
            test.steps.append(load_step(row, where))
            continue
        filled(row, where, "item")
        if (test.id, row["item"]) in items:
            raise InputError(f"{where}: this test already has a check named `{row['item']}`")
        items.add((test.id, row["item"]))
        checks.append((where, test, row))
    if not ended:
        raise InputError(f"{path.name}: no `end` row, so the test run did not finish")
    if not tests:
        raise InputError(f"{path.name}: no test")
    for where, test, row in checks:  # after every step is known
        if "result" in row:
            raise InputError(f"{where}: remove `result`; this program compares the values itself")
        judge = judge_lines if "kind" in row else judge_value
        test.checks.append(judge(row, test, where))
    return tests


def load_step(row: Any, where: str) -> Step:
    kind = choose(row, where, "kind", KINDS)
    if kind in LEVELLED:
        filled(row, where, "level")
    if kind == "event":
        filled(row, where, "meaning")
    optional = {name: pick(row, where, name, TEXT, "") for name in ("level", "channel", "meaning")}
    time_ms = pick(row, where, "time_ms", NUMBER)
    return Step(time_ms, kind, pick(row, where, "text", TEXT), **optional)


# ---------------------------------------------------------------- comparing


def judge_lines(row: Any, test: Case, where: str) -> Check:
    """Compare all event or log lines of one channel, taken from the recorded steps."""
    source = choose(row, where, "kind", LEVELLED), pick(row, where, "channel", TEXT, "")
    if "actual" in row:
        raise InputError(f"{where}: remove `actual`; it is taken from the recorded steps")
    expected = text_list(row, where, "expected")
    steps = test.sources.get(source, [])
    for line in expected:
        if line not in [step.line for step in steps]:
            check_ranges(line, where)
    test.compared.add(source)
    same = len(expected) == len(steps) and all(
        line_matches(line, step.line) for line, step in zip(expected, steps, strict=True)
    )
    nothing = "沒有事件" if source[0] == "event" else "沒有 log"
    meanings = {step.line: step.meaning for step in steps if step.meaning}

    def listed(lines: list[str]) -> str:
        named = [f"{line}（{meanings[line]}）" if line in meanings else line for line in lines]
        return "\n".join([f"{len(lines)} 筆：", *named]) if lines else nothing

    brief = f"{len(steps)} 筆，與預期相同" if steps else f"{nothing}，與預期相同"
    result = PASS if same else FAIL
    actual = listed([step.line for step in steps])
    others = [channel or "沒有名稱" for kind, channel in test.sources if kind == source[0]]
    if not steps and others and not same:
        actual += f"（收到的通道：{'、'.join(others)}）"
    return Check(row["item"], listed(expected), actual, result, brief if same else "")


def check_ranges(line: str, where: str) -> None:
    for text in RANGE_LIKE.findall(line):
        found = RANGE.fullmatch(text)
        if found is None or Decimal(found[1]) > Decimal(found[2]):
            raise InputError(f"{where}: `{text}` is not a range; write it like `<20..25>`")


def line_matches(expected: str, actual: str) -> bool:
    """Whole-line comparison; `<20..25>` stands for a number in that range."""
    if expected == actual:
        return True
    texts = RANGE.split(expected)  # text, low, high, text, low, high, ..., text
    pattern = rf"(-?{DIGITS})".join(re.escape(text) for text in texts[::3])
    found = re.fullmatch(pattern, actual, re.DOTALL)
    return found is not None and all(
        Decimal(low) <= Decimal(value) <= Decimal(high)
        for low, value, high in zip(texts[1::3], found.groups(), texts[2::3], strict=True)
    )


def judge_value(row: Any, test: Case, where: str) -> Check:
    actual = pick(row, where, "actual", VALUE)
    unit = f" {row['unit']}" if pick(row, where, "unit", TEXT, "") else ""
    if "min" in row or "max" in row:
        if "expected" in row:
            raise InputError(f"{where}: use `expected`, or `min` and `max`, not both")
        low, high = (pick(row, where, name, NUMBER) for name in ("min", "max"))
        actual = pick(row, where, "actual", NUMBER)
        same = low <= actual <= high
        shown = f"{low} 到 {high}", str(actual)
    else:
        expected = pick(row, where, "expected", VALUE)
        same = same_value(expected, actual)
        if not same and isinstance(expected, str) and RANGE.search(expected):
            raise InputError(f"{where}: a range in one value needs `min` and `max`")
        shown = str(expected), str(actual)
        if not same and shown[0] == shown[1]:  # "40" and 40 look alike
            shown = json.dumps(expected), json.dumps(actual)
    result = FAIL if not same else PASS if was_received(actual, test) else OPEN
    return Check(row["item"], f"{shown[0]}{unit}", f"{shown[1]}{unit}", result)


def same_value(expected: Any, actual: Any) -> bool:
    if isinstance(expected, bool) or isinstance(actual, bool):
        return expected is actual
    return bool(expected == actual)


def was_received(actual: Any, test: Case) -> bool:
    """A record must not claim a value that no reply, event or log line contains."""
    received = [step.text for step in test.steps if step.kind != "sent"]
    if isinstance(actual, bool):
        return any(re.search(rf"\b{actual}\b", text, re.IGNORECASE | re.ASCII) for text in received)
    if isinstance(actual, (int, float)):
        wanted = Decimal(str(actual))
        return any(wanted in numbers_in(text) for text in received)
    lines = clean_lines(actual)
    if not lines:
        return any(not clean_lines(text) for text in received)
    for text in received:
        found = clean_lines(text)
        starts = range(len(found) - len(lines) + 1)
        if any(found[start : start + len(lines)] == lines for start in starts):
            return True
    return False


def clean_lines(text: str) -> list[str]:
    """The lines without spaces at their ends and without empty lines around them."""
    return "\n".join(line.rstrip() for line in text.split("\n")).strip("\n").splitlines()


def numbers_in(text: str) -> set[Decimal]:
    text = THOUSANDS.sub(lambda found: found[0].replace(",", ""), text)
    return {
        Decimal(int(found["hex"], 16)) if found["hex"] else Decimal(found["plain"])
        for found in NUMBER_TEXT.finditer(text)
    }


# ----------------------------------------------------------- delivery data


@dataclass
class Feature:
    name: str
    status: str
    note: str
    simulated: bool


@dataclass
class Outcome:
    """One program check or one real-device row."""

    name: str
    result: str
    note: str
    command: str = ""


@dataclass
class Delivery:
    title: str
    version: str
    date: str
    spec: str
    change_summary: str
    scope: str
    tests_not_run: list[str]
    changed_tests: list[str]
    limits: list[str]
    rerun: list[str]
    answers: list[tuple[str, str]]
    terms: list[tuple[str, str]]
    environment: list[tuple[str, str]]
    features: list[Feature]
    checks: list[Outcome]
    device: list[Outcome]

    @property
    def unchecked(self) -> list[Feature]:
        return [feature for feature in self.features if feature.status]


def load_delivery(path: Path, tests: dict[str, Case]) -> Delivery:
    where = path.name
    data = parse(read(path), where)
    filled(data, where, "title", "version", "date", "spec", "change_summary")
    delivery = Delivery(
        title=data["title"],
        version=data["version"],
        date=data["date"],
        spec=data["spec"],
        change_summary=data["change_summary"],
        scope=choose(data, where, "scope", SCOPES),
        tests_not_run=text_list(data, where, "tests_not_run"),
        changed_tests=text_list(data, where, "changed_tests"),
        limits=text_list(data, where, "limits"),
        rerun=text_list(data, where, "rerun"),
        answers=load_pairs(data, where, "answers"),
        terms=load_pairs(data, where, "terms"),
        environment=load_pairs(data, where, "environment"),
        features=load_features(pick(data, where, "features", LIST), where, tests),
        checks=load_checks(pick(data, where, "checks", LIST), where),
        device=[load_device_row(row, where) for row in pick(data, where, "device", LIST)],
    )
    if delivery.scope == "all":
        if delivery.tests_not_run:
            raise InputError(f"{where}: with scope `all`, `tests_not_run` must be empty")
        for feature in delivery.features:
            if feature.status == "not selected":
                raise InputError(f"{where}: with scope `all`, `{feature.name}` is selected")
    functional = delivery.checks[0]
    together = worst(test.result for test in tests.values())
    if functional.result == PASS and together != PASS:  # the record decides, not the exit code
        functional.result = FAIL if together == FAIL else "BLOCKED"
        functional.note = "有測試未通過或沒有證據，見 HTML 測試報告"
    return delivery


def load_pairs(data: Any, where: str, name: str) -> list[tuple[str, str]]:
    pairs = pick(data, where, name, LIST)
    for pair in pairs:
        texts = isinstance(pair, list) and all(isinstance(text, str) for text in pair)
        if not texts or len(pair) != 2:
            raise InputError(f"{where}: each `{name}` entry must be [name, text]")
    return [(name, text) for name, text in pairs]


def load_features(rows: list[Any], where: str, tests: dict[str, Case]) -> list[Feature]:
    tested = dict.fromkeys(test.feature for test in tests.values())
    features: dict[str, Feature] = {}
    for row in rows:
        filled(row, f"{where} features", "name")
        name = row["name"]
        place = f"{where} feature `{name}`"
        if name in features:
            raise InputError(f"{place}: is listed twice")
        status = ""
        if name not in tested:
            status = choose(row, f"{place} has no test in the record", "status", NOT_TESTED)
        elif "status" in row:
            status = choose(row, f"{place} has tests in the record", "status", (PARTLY,))
        if status:
            filled(row, place, "note")
        note = pick(row, place, "note", TEXT, "")
        features[name] = Feature(name, status, note, pick(row, place, "simulated", FLAG, False))
    missing = [name for name in tested if name not in features]
    if missing:
        raise InputError(f"{where}: `features` does not list {', '.join(missing)}")
    return list(features.values())


def load_checks(rows: list[Any], where: str) -> list[Outcome]:
    """The four program checks first and in a fixed order, then any others."""
    found: dict[str, Outcome] = {}
    for row in rows:
        filled(row, f"{where} checks", "name", "command")
        place = f"{where} check `{row['name']}`"
        if row["name"] in found:
            raise InputError(f"{place}: is listed twice; give each command its own name")
        result = choose(row, place, "result", (PASS, FAIL, "BLOCKED"))
        if result != PASS:
            filled(row, place, "note")
        note = pick(row, place, "note", TEXT, "")
        found[row["name"]] = Outcome(row["name"], result, note, row["command"])
    for name in PROGRAM_CHECKS:
        if name not in found:
            raise InputError(f"{where}: `checks` does not have {name}")
    return [found.pop(name) for name in PROGRAM_CHECKS] + list(found.values())


def load_device_row(row: Any, where: str) -> Outcome:
    filled(row, f"{where} device", "id", "item")
    place = f"{where} device `{row['id']}`"
    result = choose(row, place, "result", DEVICE_WORDS)
    if result != "not run":
        filled(row, place, "note")  # what was seen on the device, or why it could not run
    return Outcome(f"{row['id']} {row['item']}", result, pick(row, place, "note", TEXT, ""))


# ----------------------------------------------------------------- verdict


def worst(results: Iterable[str]) -> str:
    seen = set(results)
    return FAIL if FAIL in seen else OPEN if OPEN in seen else PASS


def verdict(tests: dict[str, Case], delivery: Delivery) -> tuple[str, str]:
    """The conclusion and the numbers behind it."""
    results = Counter(test.result for test in tests.values())
    checks = {check.result for check in delivery.checks}
    device = Counter(row.result for row in delivery.device)
    waiting = device["not run"] + device["BLOCKED"]
    unchecked = (
        f"{len(delivery.features)} 個功能中有 {len(delivery.unchecked)} 個沒有檢查"
        if delivery.unchecked
        else ""
    )
    if results[FAIL] or FAIL in checks or device[FAIL]:
        words = "不能交付，有項目未通過"
    elif results[OPEN] or "BLOCKED" in checks:
        words = "還不能算完成，有項目沒有證據或沒有完成"
    elif not any(test.change for test in tests.values()):
        words = "還不能算完成，沒有測試檢查這次的修改"
    elif waiting:
        words = f"還不能算完成，還有 {waiting} 個項目要在真的硬體上測"
    else:
        words = f"可以交付，但 {unchecked}" if unchecked else "可以交付"
    numbers = (
        f"跑了 {len(tests)} 個測試：{results[PASS]} 個通過、{results[FAIL]} 個未通過、"
        f"{results[OPEN]} 個沒有證據。"
    )
    if unchecked and unchecked not in words:
        numbers += f"{unchecked}。"
    return words, numbers


def coverage(tests: dict[str, Case], delivery: Delivery) -> list[str]:
    """What ran and what did not, by name."""
    ran = Counter(test.feature for test in tests.values())
    return [
        f"實際跑的測試：{len(tests)} 個（{'、'.join(f'{n} {count} 個' for n, count in ran.items())}）",
        counted("沒有跑的測試", delivery.tests_not_run),
        counted("沒有檢查到的功能", [feature.name for feature in delivery.unchecked]),
    ]


def counted(words: str, names: list[str]) -> str:
    return f"{words}：{len(names)} 個" + (f"（{'、'.join(names)}）" if names else "")


# -------------------------------------------------------------------- HTML


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def multiline(value: str) -> str:
    if not value:
        return "（空白）"
    if "\n" not in value:
        return esc(value)
    return "".join(f'<span class="lines">{esc(line)}</span>' for line in value.split("\n"))


def mark(result: str, words: str) -> str:
    return f'<span class="{RESULT_CLASS.get(result, "na")}">{esc(words)}</span>'


def table(head: tuple[str, ...], rows: list[list[str]], style: str = "stack") -> str:
    """`rows` hold finished HTML."""
    top = "".join(f"<th>{esc(name)}</th>" for name in head)
    body = "".join(
        "<tr>"
        + "".join(f'<td data-l="{esc(h)}">{c}</td>' for h, c in zip(head, row, strict=True))
        + "</tr>"
        for row in rows
    )
    return (
        f'<div class="scroll"><table class="{style}"><thead><tr>{top}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def pair_table(pairs: list[tuple[str, str]]) -> str:
    rows = [[esc(name), esc(text)] for name, text in pairs]
    return table(("項目", "說明"), rows) if rows else "<p>沒有。</p>"


def bullets(items: list[str]) -> str:
    listed = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f"<ul>{listed}</ul>" if items else "<p>沒有。</p>"


def source_name(source: tuple[str, str]) -> str:
    kind, channel = source
    return f"{kind}：{channel}" if channel else kind


def evidence(test: Case) -> str:
    """Every recorded step: first what was sent and replied, then each event or log channel."""
    parts: list[tuple[str, tuple[str, ...], list[list[str]]]] = []
    talk = [step for step in test.steps if step.kind not in LEVELLED]
    if talk:
        words = {"sent": "送出", "reply": "回覆"}
        rows = [[esc(s.time_ms), words[s.kind], esc(s.text)] for s in talk]
        parts.append((f"送出與回覆（{len(talk)} 筆）", ("時間（ms）", "方向", "內容"), rows))
    for source, steps in test.sources.items():
        head: tuple[str, ...] = ("時間（ms）", "內容", "等級")
        rows = [[esc(s.time_ms), esc(s.text), esc(s.level)] for s in steps]
        if source[0] == "event":
            head += ("意思",)
            rows = [[*row, esc(s.meaning)] for row, s in zip(rows, steps, strict=True)]
        note = "" if source in test.compared else "，沒有比對"
        parts.append((f"{source_name(source)}（{len(steps)} 筆{note}）", head, rows))
    opened = " open" if test.result != PASS else ""
    return "".join(
        f"<details{opened}><summary>{esc(title)}</summary>{table(head, rows, 'msg')}</details>"
        for title, head, rows in parts
    )


def case_block(test: Case, anchor: str) -> str:
    rows = [
        [
            esc(c.item),
            multiline(c.expected),
            multiline(c.brief or c.actual),
            mark(c.result, RESULT_WORDS[c.result]),
        ]
        for c in test.checks
    ]
    checks = table(("檢查項目", "預期", "實際", "結果"), rows) if rows else ""
    return (
        f'<div class="item" id="{anchor}"><h4>{esc(test.name)}</h4><dl class="about">'
        f"<dt>測試目的</dt><dd>{esc(test.purpose)}</dd>"
        f"<dt>測試方法</dt><dd>{esc(test.method)}</dd>"
        f"<dt>測試結果</dt><dd>{mark(test.result, RESULT_WORDS[test.result])}</dd></dl>"
        f'{checks}<div class="data">{evidence(test)}</div></div>'
    )


def before_after(tests: list[Case], before: dict[str, Case]) -> str:
    """The checks whose actual value differs from the record of the old program."""
    rows = []
    same = 0
    for test in tests:
        old = {c.item: c.actual for c in before[test.id].checks} if test.id in before else {}
        for check in test.checks:
            if old.get(check.item) == check.actual:
                same += 1
                continue
            name = f"{test.name}：{check.item}" if len(tests) > 1 else check.item
            earlier = multiline(old[check.item]) if check.item in old else "當時沒有這個檢查"
            rows.append([esc(name), multiline(check.expected), earlier, multiline(check.actual)])
    parts = ["<h3>修改前後對照</h3>"]
    if rows:
        parts.append(table(("檢查項目", "預期", "修改前", "修改後"), rows))
    if same:
        parts.append(f"<p>另外 {same} 個檢查前後相同。</p>")
    return "".join(parts)


@dataclass
class Report:
    tests: dict[str, Case]
    before: dict[str, Case] | None
    delivery: Delivery
    split_over: int
    numbers: dict[str, str] = field(init=False)  # feature -> section number, such as 2-1

    def __post_init__(self) -> None:
        self.numbers = {}
        names = dict.fromkeys(test.feature for test in self.tests.values())
        for chapter, change in ((2, True), (3, False)):
            chosen = [n for n in names if any(t.change for t in self.tests_of(n)) == change]
            for number, name in enumerate(chosen, start=1):
                self.numbers[name] = f"{chapter}-{number}"

    def tests_of(self, feature: str) -> list[Case]:
        return [test for test in self.tests.values() if test.feature == feature]

    def is_split(self, feature: str) -> bool:
        return sum(len(test.steps) for test in self.tests_of(feature)) > self.split_over

    def cases(self, feature: str) -> str:
        return "".join(
            case_block(test, f"t{self.numbers[feature]}-{number}")
            for number, test in enumerate(self.tests_of(feature), start=1)
        )

    def detail_pages(self) -> dict[str, str]:
        return {
            f"detail-{number}.html": f"<h2>{esc(number)} {esc(name)}</h2>{self.cases(name)}"
            for name, number in self.numbers.items()
            if self.is_split(name)
        }

    def chapter(self, chapter: int) -> str:
        parts = []
        for name, number in self.numbers.items():
            if not number.startswith(f"{chapter}-"):
                continue
            parts.append(f'<h3 id="f{number}">{esc(number)} {esc(name)}</h3>')
            if not self.is_split(name):
                parts.append(self.cases(name))
                continue
            rows = [
                [
                    f'<a href="detail-{number}.html#t{number}-{place}">{esc(test.name)}</a>',
                    esc(test.purpose),
                    mark(test.result, RESULT_WORDS[test.result]),
                ]
                for place, test in enumerate(self.tests_of(name), start=1)
            ]
            parts.append("<p>記錄很長，點測試名稱看預期、實際和全部記錄。</p>")
            parts.append(table(("測試", "測試目的", "結果"), rows))
        return "".join(parts)

    def overview_row(self, feature: Feature) -> list[str]:
        tests = self.tests_of(feature.name)
        name = esc(feature.name)
        if tests:
            number = self.numbers[feature.name]
            name = f'<a href="#f{number}">{esc(number)} {name}</a>'
        result = worst(test.result for test in tests)
        if feature.status and result != FAIL:
            shown = mark(OPEN, UNCHECKED[feature.status])
        else:
            shown = mark(result, RESULT_WORDS[result])
        kinds = Counter(step.kind for test in tests for step in test.steps)
        note = [feature.note] if feature.note else []
        if feature.simulated:
            note.append("沒有在真的硬體上測過。")
        numbers = [str(len(tests)), str(kinds["event"]), str(kinds["log"])]
        return [name, shown, *numbers, esc(" ".join(note))]

    def overall(self) -> str:
        delivery = self.delivery
        words, numbers = verdict(self.tests, delivery)
        head = ("功能", "結果", "測試數", "收到的 event", "收到的 log", "說明")
        scope = f"選擇的範圍：{SCOPES[delivery.scope]}"
        parts = [
            f'<div class="verdict"><b>結論：{esc(words)}。</b><span>{esc(numbers)}</span></div>',
            table(head, [self.overview_row(feature) for feature in delivery.features]),
            "<h3>測試範圍</h3>",
            bullets([scope, *coverage(self.tests, delivery)]),
            "<h3>問題總覽</h3>",
            bullets(self.problems()),
        ]
        if delivery.device:
            rows = [
                [esc(row.name), mark(row.result, DEVICE_WORDS[row.result]), esc(row.note)]
                for row in delivery.device
            ]
            parts.append("<h3>要在真的硬體上測的項目</h3>")
            parts.append(table(("項目", "結果", "說明"), rows))
        parts += ["<h3>未涵蓋範圍與使用限制</h3>", bullets(delivery.limits)]
        return "".join(parts)

    def problems(self) -> list[str]:
        found = []
        for test in self.tests.values():
            place = f"{test.feature}／{test.name}"
            found += [f"{place}：{c.item} 與預期不同。" for c in test.checks if c.result == FAIL]
            found += [f"{place}：{gap}。" for gap in test.gaps]
        for row in (*self.delivery.checks, *self.delivery.device):
            if row.result in (FAIL, "BLOCKED"):
                found.append(f"{row.name}：{DEVICE_WORDS[row.result]}。{row.note}")
        return found

    def change(self) -> str:
        delivery = self.delivery
        changed = [test for test in self.tests.values() if test.change]
        parts = [
            f"<p>規格：{esc(delivery.spec)}。{esc(delivery.change_summary)}</p>",
            "<h3>刻意改變的原有行為</h3>",
            bullets(delivery.changed_tests),
        ]
        if self.before is not None and changed:
            parts.append(before_after(changed, self.before))
        parts.append(self.chapter(2) or "<p>這次的修改沒有對應的測試。</p>")
        return "".join(parts)

    def program_checks(self) -> str:
        rows = [
            [
                esc(check.name),
                f"<code>{esc(check.command)}</code>",
                mark(check.result, DEVICE_WORDS[check.result]),
                esc(check.note),
            ]
            for check in self.delivery.checks
        ]
        answers = [f"{question}：{answer}" for question, answer in self.delivery.answers]
        checks = table(("檢查", "指令", "結果", "說明"), rows)
        return f"{checks}<h3>交付前問使用者的問題</h3>{bullets(answers)}"

    def sections(self) -> list[tuple[str, str, str]]:
        delivery = self.delivery
        commands = "".join(f"<p><code>{esc(command)}</code></p>" for command in delivery.rerun)
        rerun = f"<p>在專案資料夾執行。這份報告的版本：{esc(delivery.version)}</p>{commands}"
        return [
            ("overall", "一、整體測試結果", self.overall()),
            ("change", "二、這次的修改", self.change()),
            ("others", "三、其他功能", self.chapter(3) or "<p>這次沒有檢查其他功能。</p>"),
            ("checks", "四、程式檢查", self.program_checks()),
            ("terms", "附錄 A 名詞", pair_table(delivery.terms)),
            ("env", "附錄 B 測試環境", pair_table(delivery.environment)),
            ("rerun", "附錄 C 怎麼再跑一次", rerun),
        ]

    def pages(self, template: str) -> dict[str, str]:
        title = esc(self.delivery.title)
        meta = esc(f"測試報告 · {self.delivery.version} · {self.delivery.date}")
        sections = self.sections()
        links = "".join(f'<a href="#{anchor}">{esc(name)}</a>' for anchor, name, _ in sections)
        bands = "".join(
            f'<section class="band{" dark" if number % 2 else ""}"><div class="wrap">'
            f'<h2 id="{anchor}">{esc(name)}</h2>{body}</div></section>\n'
            for number, (anchor, name, body) in enumerate(sections)
        )
        nav = f'<nav class="nav">{links}</nav>'
        pages = {"index.html": fill(template, title=title, meta=meta, nav=nav, sections=bands)}
        back = '<nav class="nav"><a href="index.html">回到測試報告</a></nav>'
        for name, body in self.detail_pages().items():
            band = f'<section class="band"><div class="wrap">{body}</div></section>'
            pages[name] = fill(template, title=title, meta=meta, nav=back, sections=band)
        return pages


def fill(template: str, **values: str) -> str:
    """One pass, so text that looks like a placeholder stays text."""
    return re.sub(r"\{\{(\w+)\}\}", lambda found: values[found.group(1)], template)


# ------------------------------------------------------------------- output


def one_line(text: str) -> str:
    """Free text on one Markdown line, shown as it is."""
    return re.sub(r"([\\`*])", r"\\\1", " ".join(text.split())).replace("<", "&lt;")


def code(command: str) -> str:
    command = " ".join(command.split()).replace("|", r"\|")
    return f"`` {command} ``" if "`" in command else f"`{command}`"


def reply_text(tests: dict[str, Case], delivery: Delivery) -> str:
    """The short report for the chat reply, as Markdown."""
    words, numbers = verdict(tests, delivery)
    ran, not_run, _ = coverage(tests, delivery)
    unchecked = delivery.unchecked
    simulated = [feature.name for feature in delivery.features if feature.simulated]
    lines = [f"**結論：{words}。** {numbers}", "", "| 檢查 | 指令 | 結果 |", "|---|---|---|"]
    for check in delivery.checks:
        name = one_line(check.name).replace("|", r"\|")
        if name == "Functional tests":
            name += f"（範圍：{SCOPES[delivery.scope]}）"
        lines.append(f"| {name} | {code(check.command)} | {check.result} |")
    details = [f"{f.name}：{UNCHECKED[f.status]}。{f.note}" for f in unchecked]
    others = [f"{c.name} {c.result}：{c.note}" for c in delivery.checks if c.result != PASS]
    others += [f"刻意改變的原有行為：{item}" for item in delivery.changed_tests]
    if simulated:
        others.append(f"沒有在真的硬體上測過：{'、'.join(simulated)}")
    for row in delivery.device:
        note = f"。{row.note}" if row.note else ""
        others.append(f"{row.name}（真的硬體）：{DEVICE_WORDS[row.result]}{note}")
    others += [f"{question}：{answer}" for question, answer in delivery.answers]
    lines += ["", *(f"- {one_line(item)}" for item in (ran, not_run))]
    lines.append(f"- 沒有檢查到的功能：{len(unchecked)} 個")
    lines += [f"  - {one_line(item)}" for item in details]
    lines += [f"- {one_line(item)}" for item in others]
    return "\n".join(lines)


def is_ours(page: Path) -> bool:
    return GENERATOR.encode() in page.read_bytes()


def keep_other_pages(folder: Path, names: Iterable[str]) -> None:
    for name in names:
        if (folder / name).is_file() and not is_ours(folder / name):
            raise InputError(f"{folder / name}: not made by this program; choose another --out")


def remove_old_report(folder: Path) -> bool:
    """Remove the pages an earlier run made; leave every other file alone."""
    removed = False
    for page in [folder / "index.html", *folder.glob("detail-*.html")]:
        if page.is_file() and is_ours(page):
            page.unlink()
            removed = True
    return removed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Make the HTML test report of one delivery.")
    parser.add_argument("--record", type=Path, required=True, help="test record, JSON Lines")
    parser.add_argument("--delivery", type=Path, required=True, help="delivery data, JSON")
    parser.add_argument("--before", type=Path, help="record of the tests on the old program")
    parser.add_argument("--out", type=Path, required=True, help="folder for index.html")
    parser.add_argument(
        "--split-over",
        type=int,
        default=300,
        metavar="N",
        help="give a feature with more than N recorded lines its own detail page",
    )
    options = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")  # type: ignore[union-attr]
    try:
        tests = load_record(options.record)
        before = load_record(options.before) if options.before else None
        delivery = load_delivery(options.delivery, tests)
        pages = Report(tests, before, delivery, options.split_over).pages(read(TEMPLATE))
        keep_other_pages(options.out, pages)
        remove_old_report(options.out)
        options.out.mkdir(parents=True, exist_ok=True)
        for name, page in pages.items():
            (options.out / name).write_bytes(page.encode("utf-8", "backslashreplace"))
    except (InputError, OSError) as error:
        print(f"No report was made. {error}", file=sys.stderr)
        try:
            if remove_old_report(options.out):
                print("The earlier report in the folder was removed.", file=sys.stderr)
        except OSError:
            print(
                f"The earlier report in {options.out} could not be removed, because a page is "
                "open or read-only. Do not use it: it is not from this run.",
                file=sys.stderr,
            )
        return 2
    print(reply_text(tests, delivery))
    return 0


if __name__ == "__main__":
    sys.exit(main())
