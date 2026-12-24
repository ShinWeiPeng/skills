"""discussion-picker-hook contracts (SPEC-0071 AC-008, AC-012 to AC-015, AC-017)."""

import contextlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
PACKAGE = ROOT / "discussion-picker-hook"
INSTALLER = PACKAGE / "scripts/install.py"


def load_installer():
    spec = importlib.util.spec_from_file_location("discussion_picker_install", INSTALLER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


picker = load_installer()

LEGACY_ASK_MATT = {
    "type": "command",
    "shell": "bash",
    "command": next(iter(picker.LEGACY_ASK_MATT_COMMANDS)),
    "timeout": 10,
}
EDITED_ASK_MATT = dict(LEGACY_ASK_MATT, command=LEGACY_ASK_MATT["command"] + " ")
OTHER = {
    "model": "opus",
    "hooks": {
        "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]}],
    },
}


class DiscussionPickerHookTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".test-tmp").mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(
            prefix="discussion-picker-hook-", dir=ROOT / ".test-tmp"
        )
        self.addCleanup(self.temporary.cleanup)
        self.home = Path(self.temporary.name) / "home"
        (self.home / ".claude").mkdir(parents=True)
        self.settings = self.home / ".claude/settings.json"

    def write(self, data):
        self.settings.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def read(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(INSTALLER), *args, "--home", str(self.home)],
            check=False,
            text=True,
            capture_output=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def commands(self):
        return [
            hook.get("command")
            for group in self.read().get("hooks", {}).get("UserPromptSubmit", [])
            for hook in group.get("hooks", [])
        ]

    def run_main(self, *args, tty=True, answer="y"):
        stdout = io.StringIO()
        with mock.patch.object(picker, "interactive", return_value=tty), mock.patch(
            "builtins.input", return_value=answer
        ) as prompt, contextlib.redirect_stdout(stdout):
            code = picker.main([*args, "--home", str(self.home)])
        return code, stdout.getvalue(), prompt

    def test_package_identity(self):
        # AC-012: package directory and release name.
        metadata = json.loads((PACKAGE / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["name"], "discussion-picker-hook")
        self.assertEqual(PACKAGE.name, "discussion-picker-hook")

    def test_install_writes_one_hook_and_keeps_other_settings(self):
        # AC-008
        self.write(OTHER)
        self.cli("install")
        self.cli("install")
        self.assertEqual(self.commands(), [picker.HOOK_COMMAND])
        settings = self.read()
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(settings["hooks"]["PreToolUse"], OTHER["hooks"]["PreToolUse"])
        self.cli("uninstall")
        self.assertEqual(self.read(), OTHER)

    def test_install_creates_settings_and_uninstall_cleans_containers(self):
        self.cli("install")
        self.assertEqual(self.commands(), [picker.HOOK_COMMAND])
        self.cli("uninstall")
        self.assertEqual(self.read(), {})

    def test_install_removes_only_exact_legacy_ask_matt_hook(self):
        # AC-014
        self.write({"hooks": {"UserPromptSubmit": [{"hooks": [LEGACY_ASK_MATT]}]}})
        result = self.cli("install")
        self.assertEqual(self.commands(), [picker.HOOK_COMMAND])
        self.assertIn("Removed", result.stdout)
        self.write({"hooks": {"UserPromptSubmit": [{"hooks": [EDITED_ASK_MATT]}]}})
        self.cli("install")
        self.assertEqual(self.commands(), [EDITED_ASK_MATT["command"], picker.HOOK_COMMAND])

    def test_invalid_settings_are_preserved(self):
        self.settings.write_text("{ broken", encoding="utf-8")
        self.cli("install", expected=1)
        self.assertEqual(self.settings.read_text(encoding="utf-8"), "{ broken")

    def test_status_reports_current_hook(self):
        self.cli("status", expected=3)
        self.cli("install")
        self.cli("status", expected=0)

    def test_offer_skips_prompt_when_installed(self):
        # AC-009: installed means no question; SPEC-0068 REQ-010 shows the result.
        self.cli("install")
        before = self.settings.read_bytes()
        for args, tty in ((("offer",), True), (("offer", "--non-interactive"), False)):
            with self.subTest(args=args, tty=tty):
                code, output, prompt = self.run_main(*args, tty=tty)
                self.assertEqual(code, 0)
                prompt.assert_not_called()
                self.assertIn("discussion-picker-hook is already installed: ", output)
                self.assertIn(str(self.settings), output)
                self.assertEqual(self.settings.read_bytes(), before)

    def test_offer_installs_after_yes_and_keeps_settings_after_no(self):
        # AC-009
        self.write(OTHER)
        code, _, prompt = self.run_main("offer", answer="n")
        self.assertEqual(code, 0)
        prompt.assert_called_once()
        self.assertEqual(self.read(), OTHER)
        code, _, _ = self.run_main("offer", answer="y")
        self.assertEqual(code, 0)
        self.assertEqual(self.commands(), [picker.HOOK_COMMAND])

    def test_offer_without_terminal_neither_asks_nor_installs(self):
        # AC-015
        for args, tty in ((("offer",), False), (("offer", "--non-interactive"), True)):
            with self.subTest(args=args, tty=tty):
                code, output, prompt = self.run_main(*args, tty=tty)
                self.assertEqual(code, 0)
                prompt.assert_not_called()
                self.assertFalse(self.settings.exists())
                self.assertIn("discussion-picker-hook", output)

    def test_hook_output_has_both_reminders(self):
        # AC-013, AC-010 superseded: ask-matt for every engineering request plus three choices.
        command = picker.HOOK_COMMAND
        self.assertTrue(command.isascii())
        self.assertTrue(command.startswith("echo '") and command.endswith("'"))
        self.assertEqual(command.count("'"), 2)
        for phrase in (
            "mattpocock-skills:ask-matt",
            "every software-engineering request",
            "new discussion",
            "working-backwards",
            "doc-coauthoring",
        ):
            self.assertIn(phrase, command)
        expected = command[len("echo '") : -1]
        ran = 0
        for argv in (
            ["sh", "-c", command],
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        ):
            if shutil.which(argv[0]) is None:
                continue
            result = subprocess.run(argv, check=False, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), expected)
            ran += 1
        if ran < 2:
            self.skipTest("both sh and powershell are required for the full AC-013 check")


if __name__ == "__main__":
    unittest.main()
