"""Release lifecycle contracts for working-backwards (SPEC-0070 AC-009, REQ-010)."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
NAME = "working-backwards"


class WorkingBackwardsReleaseTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".test-tmp").mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(
            prefix="working-backwards-release-", dir=ROOT / ".test-tmp"
        )
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.package = self.root / NAME
        shutil.copytree(
            ROOT / NAME,
            self.package,
            ignore=shutil.ignore_patterns("dist", "__pycache__", ".changeset"),
        )
        subprocess.run(["git", "-C", str(self.root), "init", "--quiet", "--template="], check=True)
        # Fixed public inputs keep these lifecycle cases valid after real releases.
        changesets = self.package / ".changeset"
        changesets.mkdir()
        data = json.loads((self.package / "package.json").read_text(encoding="utf-8"))
        data["version"] = "0.0.0"
        (self.package / "package.json").write_text(json.dumps(data), encoding="utf-8")
        (self.package / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
        (changesets / "release-state.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "current_version": "0.0.0",
                    "production_fingerprint": None,
                    "applied_changesets": [],
                }
            )
        )
        (changesets / "initial-working-backwards.md").write_text(
            '---\n"working-backwards": minor\n---\nInitial public contract fixture.\n'
        )
        (changesets / "release-intent.json").write_text(
            json.dumps(
                {
                    "bump": "minor",
                    "changesets": ["initial-working-backwards"],
                    "summary": {
                        "Breaking Changes": [],
                        "Added": ["Initial workflow"],
                        "Changed": [],
                        "Fixed": [],
                    },
                }
            )
        )
        self.stage()

    def stage(self):
        subprocess.run(
            ["git", "-C", str(self.root), "add", "--all"], check=True, capture_output=True
        )

    def cli(self, operation, expected=0):
        result = subprocess.run(
            [sys.executable, str(self.package / "scripts/release.py"), operation],
            cwd=self.root,
            text=True,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.stderr = result.stderr
        return result.stdout.strip()

    def read(self, path):
        return json.loads((self.package / path).read_text(encoding="utf-8"))

    def replace_while_locked(self, failures, calls, sleeps, raised):
        """Run replace_generated while the final rename is locked for its first attempts."""
        spec = importlib.util.spec_from_file_location(
            "working_backwards_release_lock", self.package / "scripts/release.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        dist = self.package / "dist"
        stage = dist / ".working-backwards-stage-lock" / "working-backwards-release"
        stage.mkdir(parents=True)
        (stage / "payload.txt").write_text("new output", encoding="utf-8")
        destination = dist / "working-backwards-release"
        # A previous build's output, which the new stage replaces.
        destination.mkdir()
        (destination / ".generated-working-backwards").write_text("old", encoding="utf-8")
        (destination / "payload.txt").write_text("old output", encoding="utf-8")
        real_replace = os.replace

        def locked_replace(source, target):
            calls.append(str(target))
            if len(calls) <= failures:
                raised.append(PermissionError(13, "Access is denied", str(source)))
                raise raised[-1]
            return real_replace(source, target)

        with (
            mock.patch("os.replace", locked_replace),
            mock.patch("time.sleep", sleeps.append),
        ):
            module.replace_generated(self.package, stage, destination)
        return destination

    def test_briefly_locked_output_rename_is_retried(self):
        # SPEC-0090 AC-002: a rename locked for a moment still replaces the output.
        calls, sleeps, raised = [], [], []
        destination = self.replace_while_locked(2, calls, sleeps, raised)
        self.assertEqual(sleeps, [0.01, 0.02])
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(set(calls)), 1)
        self.assertEqual((destination / "payload.txt").read_text(encoding="utf-8"), "new output")

    def test_lasting_output_lock_stops_after_eight_attempts(self):
        # SPEC-0090 AC-003: give up with the original error after eight attempts.
        calls, sleeps, raised = [], [], []
        with self.assertRaises(PermissionError) as caught:
            self.replace_while_locked(100, calls, sleeps, raised)
        self.assertIs(caught.exception, raised[-1])
        self.assertEqual(len(calls), 8)
        self.assertEqual(sleeps, [0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64])

    def test_real_package_passes_check(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / NAME / "scripts/release.py"), "check"],
            text=True,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_registered_without_marketplace(self):
        packages = json.loads((ROOT / "release-packages.json").read_text(encoding="utf-8"))[
            "packages"
        ]
        entry = packages[NAME]
        self.assertEqual(entry["root"], NAME)
        self.assertEqual(entry["version_branch"], "plugin-release/working-backwards")
        self.assertEqual(entry["publication_branch"], "working-backwards-release")
        marketplace = json.loads(
            (ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8")
        )
        self.assertNotIn(NAME, [plugin["name"] for plugin in marketplace["plugins"]])
        self.assertFalse((ROOT / NAME / ".claude-plugin").exists())
        self.assertFalse((ROOT / NAME / ".codex-plugin").exists())
        self.assertTrue((ROOT / ".github/workflows/working-backwards.yml").is_file())

    def test_initial_minor_release_is_idempotent(self):
        self.cli("check")
        self.cli("apply-intent")
        self.assertEqual(self.read("package.json")["version"], "0.1.0")
        self.assertTrue(
            (self.package / ".changeset/applied/0.1.0/initial-working-backwards.md").is_file()
        )
        self.assertFalse((self.package / ".changeset/release-intent.json").exists())
        self.stage()
        self.assertFalse(json.loads(self.cli("apply-intent"))["changed"])
        self.assertIn("## 0.1.0", (self.package / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_changed_production_requires_intent(self):
        self.cli("apply-intent")
        self.stage()
        fingerprint = self.cli("fingerprint")
        (self.package / "skills/working-backwards/untracked.md").write_text("local only")
        self.assertEqual(self.cli("fingerprint"), fingerprint)
        self.cli("check")
        source = self.package / "skills/working-backwards/SKILL.md"
        source.write_text(source.read_text(encoding="utf-8") + "\n變更。\n", encoding="utf-8")
        self.assertNotEqual(self.cli("fingerprint"), fingerprint)
        self.cli("check", expected=1)

    def test_publication_has_no_plugin_or_marketplace_files(self):
        self.cli("apply-intent")
        self.stage()
        first = json.loads(self.cli("assemble"))
        self.assertEqual(first, json.loads(self.cli("assemble")))
        self.cli("validate")
        publication = self.package / "dist" / (NAME + "-release")
        files = {
            p.relative_to(publication).as_posix() for p in publication.rglob("*") if p.is_file()
        }
        self.assertIn("publication-record.json", files)
        self.assertIn(NAME + "/skills/working-backwards/SKILL.md", files)
        self.assertIn(NAME + "/scripts/install.py", files)
        for path in files:
            self.assertNotIn(".claude-plugin", path)
            self.assertNotIn(".codex-plugin", path)
            self.assertNotIn("marketplace.json", path)
        self.assertEqual(first["source_tag"], NAME + "@0.1.0")
        artifact = self.package / "dist" / NAME / "skills/working-backwards/SKILL.md"
        artifact.write_text("drift")
        self.cli("validate", expected=1)


if __name__ == "__main__":
    unittest.main()
