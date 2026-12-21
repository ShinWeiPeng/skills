import pathlib
import unittest


ROOT = (
    next(
        p
        for p in pathlib.Path(__file__).resolve().parents
        if (p / "CLAUDE.md").is_file()
    )
    / "skills/engineering/clarify-improvement-proposals"
)
TEXT = (ROOT / "SKILL.md").read_text(encoding="utf-8")


class ValidationWorkflowSkillTests(unittest.TestCase):
    def test_validation_rows_name_a_verification_layer(self) -> None:
        for phrase in (
            "| Criterion | Verification layer |",
            "`\u958b\u767c\u6a5f`",
            "`\u5be6\u6a5f`",
            "`validate-on-device`",
            "A host test, build or smoke run never proves them",
            "never invent a universal time window",
        ):
            self.assertIn(phrase, TEXT)

    def test_product_algorithm_decisions_are_required(self) -> None:
        metadata = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        for phrase in (
            "Screen every product feature",
            "specific `not applicable` reason",
            "Algorithm impact",
            "quantitative acceptance thresholds",
        ):
            self.assertIn(phrase, TEXT)
        self.assertIn("screen product features for algorithm decisions", metadata)

    def test_no_removed_governance_dependencies(self) -> None:
        for removed in (
            "govern-modular-event-architecture",
            "engineering-risk-routing",
            "spec-governance.reconcile",
            "architecture_cli.py",
        ):
            self.assertNotIn(removed, TEXT)

    def test_questions_go_through_grilling_and_the_spec(self) -> None:
        self.assertIn("through `grilling`: one question at a time", TEXT)
        self.assertIn("\u958b\u59cb\u57f7\u884c", TEXT)


if __name__ == "__main__":
    unittest.main()
