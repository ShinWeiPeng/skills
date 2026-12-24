"""Every governed-engineering-skills release must move the Claude plugin version.

Claude Code decides whether an installed plugin has an update from the
``version`` in ``.claude-plugin/plugin.json``. A release that leaves it
unchanged never reaches users (SPEC-0078).
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PACKAGE = "governed-engineering-skills"
SCRIPT = ROOT / PACKAGE / "plugins" / PACKAGE / "scripts" / "version_governance.py"
_SPEC = importlib.util.spec_from_file_location("version_governance", SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
governance = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(governance)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


class ClaudePluginVersionReleaseTests(unittest.TestCase):
    def make_package(self, *, claude_version="1.4.0"):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        package = Path(temporary.name) / PACKAGE
        plugin = package / "plugins" / PACKAGE
        (plugin / "skills").mkdir(parents=True)
        (plugin / ".changeset").mkdir()
        write_json(plugin / "package.json", {"name": PACKAGE, "version": "0.27.0", "private": True})
        write_json(plugin / ".codex-plugin" / "plugin.json", {"name": PACKAGE, "version": "0.27.0"})
        (plugin / "CHANGELOG.md").write_text(
            "# Governed Engineering Skills\n\n## 0.27.0\n\n### Added\n\n- Earlier.\n",
            encoding="utf-8",
        )
        (plugin / ".changeset" / "earlier.md").write_text(
            f'---\n"{PACKAGE}": minor\n---\n\nEarlier.\n', encoding="utf-8"
        )
        state = {
            "schema_version": "2.0",
            "current_version": "0.27.0",
            "previous_version": "0.26.0",
            "bump": "minor",
            "production_fingerprint": "",
            "applied_changesets": ["earlier"],
        }
        write_json(plugin / ".changeset" / "release-state.json", state)
        state["production_fingerprint"] = governance.production_fingerprint(plugin)
        write_json(plugin / ".changeset" / "release-state.json", state)
        if claude_version is not None:
            write_json(
                package / ".claude-plugin" / "plugin.json",
                {"name": "mattpocock-skills", "version": claude_version, "skills": []},
            )
        return package, plugin

    def queue_release(self, plugin, bump):
        (plugin / "skills" / "change.md").write_text("changed", encoding="utf-8")
        (plugin / ".changeset" / "change.md").write_text(
            f'---\n"{PACKAGE}": {bump}\n---\n\nChange.\n', encoding="utf-8"
        )
        write_json(
            plugin / ".changeset" / "release-intent.json",
            {"bump": bump, "changesets": ["change"], "summary": {"Changed": ["Change."]}},
        )

    def apply_intent(self, plugin):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(plugin), "apply-intent"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_release_apply_command_is_the_tested_entrypoint(self):
        packages = read_json(ROOT / "release-packages.json")["packages"]
        command = packages[PACKAGE]["commands"]["apply"]
        self.assertEqual(Path(command[1]).as_posix(), SCRIPT.relative_to(ROOT).as_posix())
        self.assertEqual(command[-1], "apply-intent")

    def test_every_release_moves_the_claude_plugin_version_by_its_bump(self):
        for bump, expected in (("patch", "1.4.1"), ("minor", "1.5.0"), ("major", "2.0.0")):
            with self.subTest(bump=bump):
                package, plugin = self.make_package()
                self.queue_release(plugin, bump)
                result = self.apply_intent(plugin)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                claude = read_json(package / ".claude-plugin" / "plugin.json")
                self.assertNotEqual(claude["version"], "1.4.0")
                self.assertEqual(claude["version"], expected)
                self.assertEqual(claude["name"], "mattpocock-skills")

    def test_release_fails_without_writing_when_claude_manifest_is_unusable(self):
        for claude_version in (None, "1.4.0-beta.1"):
            with self.subTest(claude_version=claude_version):
                _package, plugin = self.make_package(claude_version=claude_version)
                self.queue_release(plugin, "patch")
                watched = [
                    plugin / "package.json",
                    plugin / ".codex-plugin" / "plugin.json",
                    plugin / ".changeset" / "release-state.json",
                    plugin / ".changeset" / "release-intent.json",
                    plugin / "CHANGELOG.md",
                ]
                before = [path.read_bytes() for path in watched]
                result = self.apply_intent(plugin)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Claude plugin manifest", result.stdout)
                self.assertEqual(before, [path.read_bytes() for path in watched])


if __name__ == "__main__":
    unittest.main()
