"""Contract tests for the lightweight spec-governance structure check."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SKILL = ROOT / "skills" / "engineering" / "spec-governance"
SCRIPT = SKILL / "scripts" / "check_spec.py"
TEMPLATE = SKILL / "references" / "spec-template.md"

spec = importlib.util.spec_from_file_location("check_spec", SCRIPT)
assert spec is not None and spec.loader is not None
check_spec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_spec)

VALID = """---
spec_id: SPEC-0001
title: Example
status: working
---

# Example

## Problem

Text.

## Solution

Text.

## Decisions

| ID | Decision |
|---|---|
| DEC-001 | Do it. |

## Discussion

### Q-001: Which way?

- **Options:** (1) a; (2) b; (3) c
- **Answer:** a
- **Result:** DEC-001

## Pending Question

None.

## Requirements

| ID | Requirement |
|---|---|
| REQ-001 | Works. |

## Acceptance Criteria

| ID | Requirement | Criterion | Verification Layer | Method | Evidence |
|---|---|---|---|---|---|
| AC-001 | REQ-001 | It works. | 開發機 | unit test | pending |

## Out of Scope

- Nothing.

## Revision History

- 2026-12-21: created.
"""


class SpecCheckTests(unittest.TestCase):
    def errors(self, text: str) -> list[str]:
        return check_spec.check_text(text)

    def test_valid_spec_passes(self) -> None:
        self.assertEqual(self.errors(VALID), [])

    def test_template_has_every_required_section(self) -> None:
        text = TEMPLATE.read_text(encoding="utf-8")
        for section in check_spec.REQUIRED_SECTIONS:
            self.assertIn("## " + section, text)

    def test_missing_section_fails(self) -> None:
        text = VALID.replace("## Out of Scope\n\n- Nothing.\n\n", "")
        self.assertIn("missing section: Out of Scope", self.errors(text))

    def test_missing_front_matter_key_fails(self) -> None:
        text = VALID.replace("title: Example\n", "")
        self.assertIn("missing front matter: title", self.errors(text))

    def test_unknown_status_fails(self) -> None:
        text = VALID.replace("status: working", "status: done")
        self.assertIn("unknown status: done", self.errors(text))

    def test_requirement_without_acceptance_fails(self) -> None:
        text = VALID.replace(
            "| REQ-001 | Works. |", "| REQ-001 | Works. |\n| REQ-002 | More. |"
        )
        self.assertIn("REQ-002 has no acceptance criterion", self.errors(text))

    def test_acceptance_must_name_a_verification_layer(self) -> None:
        text = VALID.replace("| 開發機 |", "| host |")
        self.assertIn(
            "AC-001 verification layer must be 開發機 or 實機", self.errors(text)
        )

    def test_duplicate_ids_fail(self) -> None:
        text = VALID.replace(
            "| DEC-001 | Do it. |", "| DEC-001 | Do it. |\n| DEC-001 | Again. |"
        )
        self.assertIn("duplicate ID: DEC-001", self.errors(text))

    def test_confirmed_spec_cannot_have_a_pending_question(self) -> None:
        text = VALID.replace("status: working", "status: confirmed").replace(
            "## Pending Question\n\nNone.", "## Pending Question\n\nWhich colour?"
        )
        self.assertIn("confirmed SPEC still has a pending question", self.errors(text))

    def test_command_line_reports_pass_and_fail(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            good = Path(directory) / "good.md"
            good.write_text(VALID, encoding="utf-8")
            bad = Path(directory) / "bad.md"
            bad.write_text(VALID.replace("## Problem", "## Trouble"), encoding="utf-8")
            self.assertEqual(check_spec.main([str(good)]), 0)
            self.assertEqual(check_spec.main([str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()
