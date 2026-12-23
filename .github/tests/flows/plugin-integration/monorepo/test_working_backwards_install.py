"""Direct-install contracts for working-backwards (SPEC-0070 AC-004, AC-005, AC-009; SPEC-0071 AC-008, AC-009, AC-017)."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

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
            # Windows writes OS errors in the console code page (e.g. cp950); make the child
            # write UTF-8 so a failure message is decoded instead of becoming None.
            env=dict(os.environ, PYTHONIOENCODING="utf-8"),
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def install(self, expected=0):
        return self.cli("install", "--source", str(self.package), expected=expected)

    def active(self):
        return self.home / ".claude/skills/working-backwards"

    def read_settings(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def commands(self, settings):
        return [
            hook.get("command")
            for group in settings.get("hooks", {}).get("UserPromptSubmit", [])
            for hook in group.get("hooks", [])
        ]

    def test_installs_skill_for_claude_code_only(self):
        # AC-004, AC-006 (REQ-006): Claude Code target only.
        self.install()
        self.assertTrue((self.active() / "SKILL.md").is_file())
        self.assertFalse((self.home / ".agents").exists())
        self.cli("install", "--target", "codex", "--source", str(self.package), expected=2)

    def test_install_writes_no_hook_and_keeps_other_settings(self):
        # SPEC-0071 AC-008: the hook belongs to discussion-picker-hook.
        self.install()
        self.install()
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)

    def test_install_and_uninstall_remove_the_legacy_hook_only(self):
        # SPEC-0071 AC-008: the 0.1.0 prompt hook is retired.
        legacy = {"type": "command", "command": next(iter(self.module.KNOWN_HOOK_COMMANDS))}
        for operation in ("install", "uninstall"):
            with self.subTest(operation=operation):
                data = json.loads(json.dumps(OTHER_SETTINGS))
                data["hooks"]["UserPromptSubmit"].append({"hooks": [legacy]})
                self.settings.write_text(json.dumps(data), encoding="utf-8")
                if operation == "install":
                    self.install()
                else:
                    self.cli("uninstall")
                self.assertEqual(self.read_settings(), OTHER_SETTINGS)

    def test_uninstall_removes_skill_and_keeps_settings(self):
        # AC-005, REQ-007
        self.install()
        self.cli("uninstall")
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)
        self.assertFalse(self.active().exists())
        self.cli("uninstall")
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)

    def test_absent_settings_stay_absent(self):
        self.settings.unlink()
        self.install()
        self.assertFalse(self.settings.exists())

    def test_invalid_settings_stop_before_any_change(self):
        self.settings.write_text("{ not json", encoding="utf-8")
        self.install(expected=1)
        self.assertEqual(self.settings.read_text(encoding="utf-8"), "{ not json")
        self.assertFalse(self.active().exists())

    def test_settings_with_unexpected_types_stop_before_any_change(self):
        # SPEC-0086 Solution 6: TypeError for a wrong settings type keeps the same outcome.
        for content in ("[]", '{"hooks": []}', '{"hooks": {"UserPromptSubmit": ["text"]}}'):
            with self.subTest(content=content):
                self.settings.write_text(content, encoding="utf-8")
                result = self.install(expected=1)
                self.assertIn("Installation stopped", result.stderr)
                self.assertEqual(self.settings.read_text(encoding="utf-8"), content)
                self.assertFalse(self.active().exists())

    def run_main(self, *args, runner=None, locate=None):
        stdout = io.StringIO()
        calls = []

        def fake_run(argv, **kwargs):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, runner if runner is not None else 0)

        patches = [mock.patch.object(self.module.subprocess, "run", fake_run)]
        if locate is not None:
            patches.append(
                mock.patch.object(self.module, "find_hook_installer", lambda source: locate)
            )
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            stack.enter_context(contextlib.redirect_stdout(stdout))
            code = self.module.main([*args, "--home", str(self.home)])
        return code, stdout.getvalue(), calls

    def test_install_offers_the_hook_from_the_same_content(self):
        # SPEC-0071 AC-009, AC-017: run discussion-picker-hook beside the package.
        shutil.copytree(ROOT / "discussion-picker-hook", self.root / "discussion-picker-hook")
        code, _, calls = self.run_main("install", "--source", str(self.package))
        self.assertEqual(code, 0)
        self.assertEqual(
            calls,
            [
                [
                    sys.executable,
                    str(self.root / "discussion-picker-hook/scripts/install.py"),
                    "offer",
                    "--home",
                    str(self.home),
                ]
            ],
        )

    def test_missing_or_failed_hook_setup_keeps_installation_successful(self):
        # SPEC-0071 AC-011 superseded by AC-017: report the reason, keep the result.
        code, output, calls = self.run_main("install", "--source", str(self.package), locate=False)
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])
        self.assertIn("discussion-picker-hook", output)
        self.assertTrue((self.active() / "SKILL.md").is_file())
        shutil.copytree(ROOT / "discussion-picker-hook", self.root / "discussion-picker-hook")
        code, output, calls = self.run_main("install", "--source", str(self.package), runner=1)
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 1)
        self.assertIn("discussion-picker-hook", output)

    def run_locked_install(self, failures):
        """Install while another process (TGitCache, antivirus) briefly locks renames."""
        real_replace = self.module.os.replace
        calls = []
        sleeps = []

        def locked_os_replace(source, destination):
            calls.append(Path(destination))
            if len(calls) <= failures:
                # The error Windows raises for a locked rename: WinError 5.
                raise PermissionError(13, "Access is denied", str(source), 5, str(destination))
            return real_replace(source, destination)

        with (
            mock.patch.object(self.module.os, "replace", locked_os_replace),
            mock.patch("time.sleep", sleeps.append),
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            code, _, _ = self.run_main("install", "--source", str(self.package), locate=False)
        return code, calls, sleeps, errors.getvalue()

    def test_briefly_locked_rename_is_retried(self):
        # SPEC-0086 AC-002: a rename locked for a moment still installs.
        code, calls, sleeps, errors = self.run_locked_install(failures=2)
        self.assertEqual(code, 0, errors)
        self.assertEqual(sleeps, [0.01, 0.02])
        self.assertEqual(calls[0], calls[2])
        self.assertTrue((self.active() / "SKILL.md").is_file())

    def test_lasting_lock_stops_after_eight_attempts_and_keeps_previous_state(self):
        # SPEC-0086 AC-004: give up with the original error; nothing changes.
        before = self.home_files()
        code, calls, sleeps, errors = self.run_locked_install(failures=100)
        self.assertEqual(code, 1)
        # The original error, not a new one: same text on every system, WinError 5 on Windows.
        self.assertIn("Access is denied", errors)
        if os.name == "nt":
            self.assertIn("WinError 5", errors)
        self.assertEqual(len(calls), 8)
        self.assertEqual(sleeps, [0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64])
        self.assertEqual(self.home_files(), before)

    def home_files(self):
        return {
            str(path.relative_to(self.home)): path.read_bytes()
            for path in self.home.rglob("*")
            if path.is_file()
        }

    def test_other_rename_errors_are_not_retried(self):
        # SPEC-0086 AC-005: only a lock (PermissionError) is worth waiting for.
        calls = []

        def broken_os_replace(source, destination):
            calls.append(destination)
            raise OSError("Injected disk failure")

        with (
            mock.patch.object(self.module.os, "replace", broken_os_replace),
            mock.patch("time.sleep") as sleep,
            contextlib.redirect_stderr(io.StringIO()) as errors,
        ):
            code, _, _ = self.run_main("install", "--source", str(self.package), locate=False)
        self.assertEqual(code, 1)
        self.assertIn("Injected disk failure", errors.getvalue())
        self.assertEqual(len(calls), 1)
        sleep.assert_not_called()

    def test_cli_failure_shows_localized_operating_system_errors(self):
        # SPEC-0086 AC-008: a non-English Windows error must reach the failure message.
        self.home = self.root / "not-a-directory"
        self.home.write_text("A file where the home directory should be", encoding="utf-8")
        # Ask the operating system for the same error, in its own language, independently.
        with self.assertRaises(OSError) as expected:
            (self.home / ".working-backwards").mkdir(parents=True, exist_ok=True)
        result = self.cli("install", "--source", str(self.package), expected=1)
        self.assertIsNotNone(result.stderr)
        self.assertIn("Installation stopped", result.stderr)
        self.assertIn(expected.exception.strerror, result.stderr)

    def test_locally_modified_skill_is_preserved(self):
        self.install()
        skill = self.active() / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nlocal edit\n", encoding="utf-8")
        self.cli("uninstall", expected=1)
        self.assertIn("local edit", skill.read_text(encoding="utf-8"))
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)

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
        self.assertEqual(self.read_settings(), OTHER_SETTINGS)

    def test_installs_from_release_tag(self):
        # AC-009: tag download, simulated with a local archive.
        version = json.loads((self.package / "package.json").read_text(encoding="utf-8"))["version"]
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as bundle:
            for path in sorted(self.package.rglob("*")):
                if path.is_file():
                    name = "skills-working-backwards-" + version + "/working-backwards/"
                    bundle.writestr(
                        name + path.relative_to(self.package).as_posix(), path.read_bytes()
                    )
            picker = ROOT / "discussion-picker-hook"
            for path in sorted(picker.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    name = "skills-working-backwards-" + version + "/discussion-picker-hook/"
                    bundle.writestr(name + path.relative_to(picker).as_posix(), path.read_bytes())
        record = json.dumps({"artifact": {"version": version}}).encode()
        requested = []

        def fake_download(url):
            requested.append(url)
            return record if url.endswith("publication-record.json") else archive.getvalue()

        stdout = io.StringIO()
        offered = []

        def fake_run(argv, **kwargs):
            offered.append(Path(argv[1]).is_file())
            return subprocess.CompletedProcess(argv, 0)

        # An explicit --version always downloads, even when run from a checkout.
        with (
            mock.patch.object(self.module, "download", fake_download),
            mock.patch.object(self.module.subprocess, "run", fake_run),
            contextlib.redirect_stdout(stdout),
        ):
            code = self.module.main(["install", "--version", "latest", "--home", str(self.home)])
        self.assertEqual(code, 0)
        # SPEC-0071 AC-017: the hook installer comes from the same archive, no third download.
        self.assertEqual(offered, [True])
        self.assertEqual(len(requested), 2)
        self.assertTrue(
            any("working-backwards-release/publication-record.json" in u for u in requested)
        )
        self.assertTrue(any("refs/tags/working-backwards%40" + version in u for u in requested))
        self.assertTrue((self.active() / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
