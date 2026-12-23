#!/usr/bin/env python3
"""Check the structure of one SPEC file. It never judges whether the content is right."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_FRONT_MATTER = ("spec_id", "title", "status")
STATUSES = ("working", "confirmed", "implemented")
REQUIRED_SECTIONS = (
    "Problem",
    "Solution",
    "Decisions",
    "Discussion",
    "Pending Question",
    "Requirements",
    "Acceptance Criteria",
    "Out of Scope",
    "Revision History",
)
LAYERS = ("開發機", "實機")
ID_PATTERN = re.compile(r"^\|\s*((?:DEC|REQ|AC)-\d{3,})\s*\|(.*)$")


def _front_matter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return {}
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        if key.strip():
            values[key.strip()] = value.strip()
    return values


def _sections(text: str) -> dict[str, str]:
    parts = re.split(r"^## (.+)$", text, flags=re.MULTILINE)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def _rows(body: str) -> list[tuple[str, list[str]]]:
    rows = []
    for line in body.splitlines():
        match = ID_PATTERN.match(line.strip())
        if match:
            cells = [cell.strip() for cell in match.group(2).strip().strip("|").split("|")]
            rows.append((match.group(1), cells))
    return rows


def check_text(text: str) -> list[str]:
    text = text.replace("\r\n", "\n")
    errors: list[str] = []
    front = _front_matter(text)
    for key in REQUIRED_FRONT_MATTER:
        if not front.get(key):
            errors.append(f"missing front matter: {key}")
    status = front.get("status", "")
    if status and status not in STATUSES:
        errors.append(f"unknown status: {status}")

    sections = _sections(text)
    for name in REQUIRED_SECTIONS:
        if name not in sections:
            errors.append(f"missing section: {name}")

    seen: set[str] = set()
    for name in ("Decisions", "Requirements", "Acceptance Criteria"):
        for row_id, _ in _rows(sections.get(name, "")):
            if row_id in seen:
                errors.append(f"duplicate ID: {row_id}")
            seen.add(row_id)

    requirements = [row_id for row_id, _ in _rows(sections.get("Requirements", ""))]
    covered: set[str] = set()
    for row_id, cells in _rows(sections.get("Acceptance Criteria", "")):
        if cells:
            covered.update(re.findall(r"REQ-\d{3,}", cells[0]))
        if len(cells) < 3 or cells[2] not in LAYERS:
            errors.append(f"{row_id} verification layer must be 開發機 or 實機")
    for requirement in requirements:
        if requirement not in covered:
            errors.append(f"{requirement} has no acceptance criterion")

    pending = sections.get("Pending Question", "").strip()
    if status == "confirmed" and pending and pending.rstrip(".").casefold() != "none":
        errors.append("confirmed SPEC still has a pending question")
    return errors


def main(argv: list[str] | None = None) -> int:
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print("usage: check_spec.py specs/SPEC-####-<slug>.md")
        return 2
    failed = False
    for path in paths:
        errors = check_text(Path(path).read_text(encoding="utf-8"))
        if errors:
            failed = True
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
