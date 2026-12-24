from __future__ import annotations

import unittest
from pathlib import Path

REPOSITORY_ROOT = next(
    p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file()
)
PLUGIN_ROOT = REPOSITORY_ROOT / "dist" / "governed-engineering-skills"
SKILLS_ROOT = PLUGIN_ROOT / "skills"
ARCHITECTURE_ROOT = (
    REPOSITORY_ROOT.parent
    if (REPOSITORY_ROOT.parent / "release-packages.json").is_file()
    else REPOSITORY_ROOT
) / "architecture"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def collapse_whitespace(text: str) -> str:
    return " ".join(text.split())


class SharedFlowCostContractTests(unittest.TestCase):
    reference: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = read(
            SKILLS_ROOT
            / "govern-modular-event-architecture"
            / "references"
            / "flow-cost-review.md"
        )

    def test_contract_defines_four_ordered_dimensions(self) -> None:
        for heading in (
            "Functional admission",
            "Execution cost and real-time feasibility",
            "Maintainability and extensibility",
            "Model assurance",
        ):
            self.assertIn(heading, self.reference)

    def test_contract_defines_assurance_verdicts_and_evidence(self) -> None:
        for token in (
            "`estimated`",
            "`calibrated`",
            "`validated`",
            "`BLOCKED`",
            "prediction error",
            "scenario coverage",
            "uncovered risks",
            "reserve source",
            "evidence reference",
            "production-equivalent",
        ):
            self.assertIn(token, self.reference)

    def test_existing_and_greenfield_flows_have_distinct_entry_rules(self) -> None:
        reference = collapse_whitespace(self.reference)
        self.assertIn("Existing project", reference)
        self.assertIn("as-is Flow", reference)
        self.assertIn("Greenfield", reference)
        self.assertIn("portable estimate", reference)
        self.assertIn("at least two structurally different candidates", reference)
        self.assertIn("external compatibility", reference)
        self.assertIn("internal orchestration", reference)

    def test_fail_closed_regression_fixtures_are_normative(self) -> None:
        for fixture in (
            "STACK-UNIT-AMBIGUITY",
            "HIDDEN-REENTRY",
            "SCENARIO-GAP",
            "BUILD-MISMATCH",
            "PREDICTION-OVERRUN",
            "MISSING-RESERVE-SOURCE",
            "AVERAGE-ONLY-REALTIME",
            "BEST-EFFORT-RISK",
        ):
            row = next(
                (
                    line
                    for line in self.reference.splitlines()
                    if line.startswith(f"| `{fixture}` ")
                ),
                "",
            )
            self.assertTrue(row, fixture)
            self.assertIn("`BLOCKED`", row)

    def test_stack_and_realtime_evidence_are_not_average_only(self) -> None:
        reference = collapse_whitespace(self.reference).casefold()
        for token in (
            "ABI",
            "RTOS",
            "LTO",
            "API units",
            "callback re-entry",
            "indirect calls",
            "large locals",
            "TLS",
            "high-water",
            "canary",
            "WCET",
            "release jitter",
            "blocking",
            "interrupt interference",
            "average-only",
        ):
            self.assertIn(token.casefold(), reference)

    def test_evolution_uses_change_scenarios_and_pareto_comparison(self) -> None:
        for token in (
            "source",
            "subscriber",
            "adapter",
            "processing stage",
            "platform variant",
            "locality",
            "leverage",
            "constraint filtering",
            "Pareto",
        ):
            self.assertIn(token, self.reference)


if __name__ == "__main__":
    unittest.main()
