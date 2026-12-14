"""Direct-install contracts for working-backwards (SPEC-0070 AC-004, AC-005, AC-007, AC-009)."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[5]
INSTALLER = ROOT / "working-backwards/scripts/install.py"

ASK_MATT_HOOK = {
    "type": "command",
    "shell": "bash",
    "command": "printf '%s' ask-matt-reminder",
}
OTHER_SETTINGS = {
    "model": "opus",
    "permissions": {"allow": ["Bash(git status)"]},
    "hooks": {
        "UserPromptSubmit": [{"hooks": [ASK_MATT_HOOK]}],
        "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]}],
    },
}


def load_installer():
    spec = importlib.util.spec_from_file_location("wb_install", INSTALLER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WorkingBackwardsInstallTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".test-tmp").mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(
            prefix="working-backwards-install-", dir=ROOT / ".test-tmp"
        )
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        (self.home / ".claude").mkdir(parents=True)
        self.settings = self.home / ".claude/settings.json"
        self.settings.write_text(json.dumps(OTHER_SETTINGS, indent=2), encoding="utf-8")
        self.package = self.root / "source"
        shutil.copytree(
            ROOT / "working-backwards",
            self.package,
            ignore=shutil.ignore_patterns("dist", "__pycache__", ".changeset"),
        )
        self.module = load_installer()

    def cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(INSTALLER), *args, "--home", str(self.home)],
            cwd=self.root,
            text=True,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def install(self, expected=0):
        return self.cli("install", "--source", str(self.package), expected=expected)

    def active(self):
        return self.home / ".claude/skills/working-backwards"

    def read_settings(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def our_hooks(self, settings):
        return [
            hook
            for group in settings.get("hooks", {}).get("UserPromptSubmit", [])
            for hook in group.get("hooks", [])
            if hook.get("command") == self.module.HOOK_COMMAND
        ]

    def test_installs_skill_for_claude_code_only(self):
        # AC-004, AC-006 (REQ-006): Claude Code target only.
        self.install()
        self.assertTrue((self.active() / "SKILL.md").is_file())
        self.assertFalse((self.home / ".agents").exists())
        self.cli("install", "--target", "codex", "--source", str(self.package), expected=2)

    def test_install_twice_adds_one_hook_and_keeps_other_settings(self):
        # AC-005
        self.install()
        self.install()
        settings = self.read_settings()
        self.assertEqual(len(self.our_hooks(settings)), 1)
        self.assertEqual(self.our_hooks(settings)[0], {"type": "command", "command": self.module.HOOK_COMMAND})
        without_ours = json.loads(json.dumps(settings))
        without_ours["hooks"]["UserPromptSubmit"] = [
            group
            for group in without_ours["hooks"]["UserPromptSubmit"]
            if self.module.HOOK_COMMAND not in [h.get("command") for h in group["hooks"]]
        ]
        self.assertEqual(without_ours, OTHER_SETTINGS)

    def test_uninstall_removes_only_our_hook_and_skill(self):
        # AC-005, REQ-007
        self.install()
        self.cli("uninstall")
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)
        self.assertFalse(self.active().exists())
        self.cli("uninstall")
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)

    def test_creates_settings_when_absent_and_cleans_up_empty_containers(self):
        self.settings.unlink()
        self.install()
        self.assertEqual(len(self.our_hooks(self.read_settings())), 1)
        self.cli("uninstall")
        self.assertEqual(self.read_settings(), {})

    def test_invalid_settings_stop_before_any_change(self):
        self.settings.write_text("{ not json", encoding="utf-8")
        self.install(expected=1)
        self.assertEqual(self.settings.read_text(encoding="utf-8"), "{ not json")
        self.assertFalse(self.active().exists())

    def test_locally_modified_skill_is_preserved(self):
        self.install()
        skill = self.active() / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nlocal edit\n", encoding="utf-8")
        self.cli("uninstall", expected=1)
        self.assertIn("local edit", skill.read_text(encoding="utf-8"))
        self.assertEqual(len(self.our_hooks(self.read_settings())), 1)

    def test_switch_and_rollback_between_versions(self):
        self.install()
        original = (self.active() / "SKILL.md").read_bytes()
        metadata = self.package / "package.json"
        data = json.loads(metadata.read_text(encoding="utf-8"))
        first = data["version"]
        major, minor, patch = first.split(".")
        data["version"] = f"{major}.{minor}.{int(patch) + 1}"
        metadata.write_text(json.dumps(data), encoding="utf-8")
        skill = self.package / "skills/working-backwards/SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nnext\n", encoding="utf-8")
        self.install()
        self.assertNotEqual((self.active() / "SKILL.md").read_bytes(), original)
        self.cli("rollback")
        self.assertEqual((self.active() / "SKILL.md").read_bytes(), original)
        self.assertIn(first, self.cli("list").stdout)
        self.assertEqual(len(self.our_hooks(self.read_settings())), 1)

    def test_hook_command_is_portable_ascii(self):
        # AC-007, REQ-009: same ASCII output in sh and Windows PowerShell.
        command = self.module.HOOK_COMMAND
        self.assertTrue(command.isascii())
        self.assertTrue(command.startswith("echo '") and command.endswith("'"))
        self.assertEqual(command.count("'"), 2)
        for phrase in ("working-backwards", "mattpocock-skills:ask-matt", "new discussion"):
            self.assertIn(phrase, command)
        expected = command[len("echo '") : -1]
        shells = {
            "sh": ["sh", "-c", command],
            "powershell": ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        }
        ran = 0
        for name, argv in shells.items():
            if shutil.which(argv[0]) is None:
                continue
            result = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, name + ": " + result.stderr)
            self.assertEqual(result.stdout.strip(), expected, name)
            ran += 1
        if ran < 2:
            self.skipTest("both sh and powershell are required for the full AC-007 check")

    def test_installs_from_release_tag(self):
        # AC-009: tag download, simulated with a local archive.
        version = json.loads((self.package / "package.json").read_text(encoding="utf-8"))["version"]
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as bundle:
            for path in sorted(self.package.rglob("*")):
                if path.is_file():
                    name = "skills-working-backwards-" + version + "/working-backwards/"
                    bundle.writestr(name + path.relative_to(self.package).as_posix(), path.read_bytes())
        record = json.dumps({"artifact": {"version": version}}).encode()
        requested = []

        def fake_download(url):
            requested.append(url)
            return record if url.endswith("publication-record.json") else archive.getvalue()

        stdout = io.StringIO()
        # An explicit --version always downloads, even when run from a checkout.
        with mock.patch.object(self.module, "download", fake_download), contextlib.redirect_stdout(stdout):
            code = self.module.main(["install", "--version", "latest", "--home", str(self.home)])
        self.assertEqual(code, 0)
        self.assertTrue(any("working-backwards-release/publication-record.json" in u for u in requested))
        self.assertTrue(any("refs/tags/working-backwards%40" + version in u for u in requested))
        self.assertTrue((self.active() / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
