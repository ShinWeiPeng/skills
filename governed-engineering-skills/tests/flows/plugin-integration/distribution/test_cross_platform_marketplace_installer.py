from __future__ import annotations

import configparser
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").is_file())


class CrossPlatformMarketplaceInstallerTests(unittest.TestCase):
    def test_linux_desktop_launcher_uses_freedesktop_terminal_contract(self) -> None:
        desktop_launcher = ROOT / "Install Governed Engineering Skills.desktop"
        gui_launcher = ROOT / "scripts" / "install-marketplace-gui.sh"

        self.assertTrue(desktop_launcher.is_file(), desktop_launcher)
        self.assertTrue(gui_launcher.is_file(), gui_launcher)
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str
        parser.read(desktop_launcher, encoding="utf-8")

        entry = parser["Desktop Entry"]
        self.assertEqual("Application", entry["Type"])
        self.assertEqual("true", entry["Terminal"])
        self.assertEqual("false", entry["DBusActivatable"])
        self.assertIn("%k", entry["Exec"])
        self.assertIn("install-marketplace-gui.sh", entry["Exec"])
        for named_terminal in ("gnome-terminal", "konsole", "xfce4-terminal"):
            self.assertNotIn(
                named_terminal, desktop_launcher.read_text(encoding="utf-8")
            )
        desktop_validator = shutil.which("desktop-file-validate")
        if desktop_validator:
            validation = subprocess.run(
                [desktop_validator, str(desktop_launcher)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(
                0, validation.returncode, validation.stdout + validation.stderr
            )

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_gui_launcher_keeps_success_and_failure_results_visible(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            scripts = temp / "scripts"
            scripts.mkdir()
            gui_launcher = scripts / "install-marketplace-gui.sh"
            shutil.copy2(ROOT / "scripts" / "install-marketplace-gui.sh", gui_launcher)
            installer = temp / "Install Governed Engineering Skills.sh"
            installer.write_text(
                '#!/bin/sh\nprintf "installer exit %s\\n" "$1"\nexit "$1"\n',
                encoding="utf-8",
            )
            gui_launcher.chmod(0o755)
            installer.chmod(0o755)

            for exit_code, result_text in (
                (0, "Installation completed successfully."),
                (23, "Installation failed."),
            ):
                with self.subTest(exit_code=exit_code):
                    result = subprocess.run(
                        [str(gui_launcher), str(exit_code)],
                        input="\n",
                        text=True,
                        capture_output=True,
                        check=False,
                    )

                    self.assertEqual(exit_code, result.returncode)
                    self.assertIn(f"installer exit {exit_code}", result.stdout)
                    self.assertIn(result_text, result.stdout)
                    self.assertIn(f"Exit code: {exit_code}", result.stdout)
                    self.assertIn("Press Enter to close this window", result.stdout)

    def test_public_installation_surface_and_provider_policy(self) -> None:
        linux_launcher = ROOT / "Install Governed Engineering Skills.sh"
        windows_launcher = ROOT / "Install Governed Engineering Skills.cmd"
        linux_installer = ROOT / "scripts" / "install-marketplace.sh"
        windows_installer = ROOT / "scripts" / "install-marketplace.ps1"
        provider_path = ROOT / "distribution" / "installer-providers.json"

        for path in (
            linux_launcher,
            windows_launcher,
            linux_installer,
            windows_installer,
            provider_path,
        ):
            self.assertTrue(path.is_file(), path)

        providers = json.loads(provider_path.read_text(encoding="utf-8"))
        self.assertEqual("governed-engineering", providers["marketplace"]["name"])
        self.assertEqual("marketplace-release", providers["marketplace"]["ref"])
        self.assertEqual(
            [".agents/plugins", "plugins/governed-engineering-skills"],
            providers["marketplace"]["sparse_paths"],
        )
        self.assertRegex(providers["codex"]["minimum_version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual("@openai/codex", providers["codex"]["package"])
        self.assertEqual("mattpocock", providers["claude"]["marketplace"])
        self.assertEqual("mattpocock-skills", providers["claude"]["plugin"])
        self.assertEqual("ShinWeiPeng/skills", providers["claude"]["source"])
        self.assertIs(False, providers["claude"]["automatic_cli_install"])
        self.assertEqual("Git.Git", providers["platforms"]["windows"]["git_package"])
        self.assertEqual("winget", providers["platforms"]["windows"]["provider"])
        self.assertEqual("apt", providers["platforms"]["debian"]["provider"])
        self.assertEqual("dnf", providers["platforms"]["fedora"]["provider"])

        marketplace = json.loads(
            (
                (
                    ROOT.parent
                    if (ROOT.parent / "release-packages.json").is_file()
                    else ROOT
                )
                / ".agents"
                / "plugins"
                / "marketplace.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual("governed-engineering-development", marketplace["name"])

        linux_text = linux_installer.read_text(encoding="utf-8")
        windows_text = windows_installer.read_text(encoding="utf-8")
        for text in (linux_text, windows_text):
            self.assertNotIn("plugin remove", text)
        self.assertIn("plugin add", linux_text)
        self.assertIn("login status", linux_text)
        self.assertIn("Invoke-CodexNative", windows_text)
        self.assertIn("Invoke-CodexChecked", windows_text)
        self.assertIn("@('login','status')", windows_text)
        self.assertIn("@('plugin','add'", windows_text)
        self.assertIn("plugin install", linux_text)
        self.assertIn("@('plugin','install'", windows_text)
        for text in (linux_text, windows_text):
            self.assertIn("mattpocock-skills", text)
            self.assertIn("https://code.claude.com/docs/en/setup", text)

        self.assertIn(
            "install-marketplace.ps1", windows_launcher.read_text(encoding="utf-8")
        )
        self.assertIn(
            "install-marketplace.sh", linux_launcher.read_text(encoding="utf-8")
        )

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_upgrades_old_codex_and_installs_marketplace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            bin_dir = temp / "bin"
            bin_dir.mkdir()
            command_log = temp / "commands.log"
            version_file = temp / "codex-version"
            version_file.write_text("0.120.0", encoding="utf-8")

            (bin_dir / "git").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            (bin_dir / "id").write_text(
                '#!/bin/sh\n[ "$1" = "-u" ] && { printf "0\\n"; exit 0; }\nexit 1\n',
                encoding="utf-8",
            )
            (bin_dir / "npm").write_text(
                "#!/bin/sh\n"
                'printf "npm %s\\n" "$*" >> "$COMMAND_LOG"\n'
                'printf "0.147.0" > "$CODEX_VERSION_FILE"\n',
                encoding="utf-8",
            )
            (bin_dir / "codex").write_text(
                "#!/bin/sh\n"
                'printf "codex %s\\n" "$*" >> "$COMMAND_LOG"\n'
                'printf "cwd %s\\n" "$PWD" >> "$COMMAND_LOG"\n'
                'case "$*" in\n'
                '  "--version") printf "codex-cli %s\\n" "$(cat "$CODEX_VERSION_FILE")" ;;\n'
                '  "login status") exit 0 ;;\n'
                '  "plugin marketplace list --json") printf \'%s\\n\' "$MARKETPLACE_JSON"; exit "${MARKETPLACE_LIST_EXIT:-0}" ;;\n'
                '  "plugin marketplace add "*) exit 0 ;;\n'
                '  "plugin marketplace upgrade governed-engineering") exit 0 ;;\n'
                '  "plugin add governed-engineering-skills@governed-engineering") exit 0 ;;\n'
                '  "plugin list --json") printf \'{"installed":[{"pluginId":"governed-engineering-skills@governed-engineering"}]}\\n\' ;;\n'
                "  *) exit 1 ;;\n"
                "esac\n",
                encoding="utf-8",
            )
            for executable in bin_dir.iterdir():
                executable.chmod(0o755)

            environment = os.environ.copy()
            environment.update(
                {
                    "PATH": f"{bin_dir}:{environment['PATH']}",
                    "COMMAND_LOG": str(command_log),
                    "CODEX_VERSION_FILE": str(version_file),
                    "MARKETPLACE_JSON": '{"marketplaces":[]}',
                    "TMPDIR": str(temp),
                }
            )
            result = subprocess.run(
                [str(ROOT / "scripts" / "install-marketplace.sh"), "--non-interactive"],
                cwd=ROOT,
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertIn("npm install --global @openai/codex@0.147.0", commands)
            self.assertIn(
                "codex plugin marketplace add https://github.com/ShinWeiPeng/skills.git "
                "--ref marketplace-release --sparse .agents/plugins --sparse "
                "plugins/governed-engineering-skills",
                commands,
            )
            self.assertNotIn("plugin remove", commands)
            codex_working_directories = [
                line.removeprefix("cwd ")
                for line in commands.splitlines()
                if line.startswith("cwd ")
            ]
            self.assertTrue(codex_working_directories)
            self.assertEqual(
                [str(temp)] * len(codex_working_directories), codex_working_directories
            )

            command_log.write_text("", encoding="utf-8")
            environment["MARKETPLACE_JSON"] = json.dumps(
                {
                    "marketplaces": [
                        {
                            "name": "governed-engineering",
                            "marketplaceSource": {
                                "sourceType": "git",
                                "source": "https://github.com/ShinWeiPeng/skills.git",
                            },
                        }
                    ]
                }
            )
            matching_result = subprocess.run(
                [str(ROOT / "scripts" / "install-marketplace.sh"), "--non-interactive"],
                cwd=ROOT,
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(
                0,
                matching_result.returncode,
                matching_result.stdout + matching_result.stderr,
            )
            self.assertIn(
                "codex plugin marketplace upgrade governed-engineering",
                command_log.read_text(encoding="utf-8"),
            )

            conflict_sources = (
                {"name": "governed-engineering", "root": "/tmp/local-marketplace"},
                {
                    "name": "governed-engineering",
                    "marketplaceSource": {
                        "sourceType": "git",
                        "source": "https://github.com/example/other.git",
                    },
                },
                [
                    {
                        "name": "governed-engineering",
                        "marketplaceSource": {
                            "sourceType": "git",
                            "source": "https://github.com/ShinWeiPeng/skills.git",
                        },
                    },
                    {"name": "governed-engineering", "root": "/tmp/local-marketplace"},
                ],
            )
            for conflict_source in conflict_sources:
                with self.subTest(conflict_source=conflict_source):
                    command_log.write_text("", encoding="utf-8")
                    marketplaces = (
                        conflict_source
                        if isinstance(conflict_source, list)
                        else [conflict_source]
                    )
                    environment["MARKETPLACE_JSON"] = json.dumps(
                        {"marketplaces": marketplaces}
                    )
                    conflict_result = subprocess.run(
                        [
                            str(ROOT / "scripts" / "install-marketplace.sh"),
                            "--non-interactive",
                        ],
                        cwd=ROOT,
                        env=environment,
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(1, conflict_result.returncode)
                    self.assertIn(
                        "conflicts with the required Git Marketplace",
                        conflict_result.stderr,
                    )
                    conflict_commands = command_log.read_text(encoding="utf-8")
                    self.assertNotIn("plugin marketplace add", conflict_commands)
                    self.assertNotIn("plugin marketplace upgrade", conflict_commands)
                    self.assertNotIn("plugin marketplace remove", conflict_commands)

            command_log.write_text("", encoding="utf-8")
            environment["MARKETPLACE_JSON"] = '{"marketplaces":[]}'
            environment["MARKETPLACE_LIST_EXIT"] = "23"
            inventory_failure = subprocess.run(
                [str(ROOT / "scripts" / "install-marketplace.sh"), "--non-interactive"],
                cwd=ROOT,
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(1, inventory_failure.returncode)
            self.assertIn(
                "Marketplace inventory could not be read", inventory_failure.stderr
            )
            failure_commands = command_log.read_text(encoding="utf-8")
            self.assertNotIn("plugin marketplace add", failure_commands)
            self.assertNotIn("plugin marketplace upgrade", failure_commands)


    def _fake_claude_posix(self, bin_dir: Path) -> None:
        (bin_dir / "claude").write_text(
            "#!/bin/sh\n"
            'printf "claude %s\\n" "$*" >> "$COMMAND_LOG"\n'
            'case "$*" in\n'
            '  "plugin marketplace list --json") printf \'%s\\n\' "$CLAUDE_MARKETPLACES"; exit "${CLAUDE_LIST_EXIT:-0}" ;;\n'
            '  "plugin marketplace add ShinWeiPeng/skills") exit 0 ;;\n'
            '  "plugin marketplace update mattpocock") exit 0 ;;\n'
            '  "plugin install mattpocock-skills@mattpocock --scope user") exit 0 ;;\n'
            '  "plugin list --json") printf \'[\\n  {"id": "mattpocock-skills@mattpocock", "scope": "user"}\\n]\\n\' ;;\n'
            "  *) exit 1 ;;\n"
            "esac\n",
            encoding="utf-8",
        )

    def _posix_environment(self, temp: Path, bin_dir: Path, log: Path) -> dict:
        environment = os.environ.copy()
        environment.update(
            {
                "PATH": f"{bin_dir}:/usr/bin:/bin",
                "COMMAND_LOG": str(log),
                "CLAUDE_MARKETPLACES": "[]",
                "TMPDIR": str(temp),
            }
        )
        return environment

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_claude_target_adds_updates_and_rejects_conflicts(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            bin_dir = temp / "bin"
            bin_dir.mkdir()
            command_log = temp / "commands.log"
            (bin_dir / "git").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            self._fake_claude_posix(bin_dir)
            for executable in bin_dir.iterdir():
                executable.chmod(0o755)
            environment = self._posix_environment(temp, bin_dir, command_log)

            def run(*arguments: str) -> subprocess.CompletedProcess[str]:
                command_log.write_text("", encoding="utf-8")
                return subprocess.run(
                    [str(ROOT / "scripts" / "install-marketplace.sh"), *arguments],
                    cwd=ROOT,
                    env=environment,
                    text=True,
                    capture_output=True,
                    check=False,
                )

            result = run("--non-interactive", "--target=claude")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertIn("claude plugin marketplace add ShinWeiPeng/skills", commands)
            self.assertIn(
                "claude plugin install mattpocock-skills@mattpocock --scope user",
                commands,
            )
            self.assertNotIn("codex", commands)
            self.assertNotIn("npm", commands)

            for listing in (
                '[{"name": "mattpocock", "source": "github", "repo": "ShinWeiPeng/skills"}]',
                '[{"name":"mattpocock","source":"git","url":"https://github.com/ShinWeiPeng/skills.git"}]',
            ):
                with self.subTest(listing=listing):
                    environment["CLAUDE_MARKETPLACES"] = listing
                    result = run("--non-interactive", "--target", "claude")
                    self.assertEqual(0, result.returncode, result.stderr)
                    commands = command_log.read_text(encoding="utf-8")
                    self.assertIn("claude plugin marketplace update mattpocock", commands)
                    self.assertNotIn("plugin marketplace add", commands)

            environment["CLAUDE_MARKETPLACES"] = (
                '[{"name": "mattpocock", "source": "github", "repo": "mattpocock/skills"}]'
            )
            result = run("--non-interactive", "--target=claude")
            self.assertEqual(1, result.returncode)
            self.assertIn("conflicts with the required source", result.stderr)
            self.assertNotIn("plugin install", command_log.read_text(encoding="utf-8"))

            environment["CLAUDE_MARKETPLACES"] = "[]"
            environment["CLAUDE_LIST_EXIT"] = "9"
            result = run("--non-interactive", "--target=claude")
            self.assertEqual(1, result.returncode)
            self.assertIn("inventory could not be read", result.stderr)
            del environment["CLAUDE_LIST_EXIT"]

            (bin_dir / "claude").unlink()
            result = run("--non-interactive", "--target=claude")
            self.assertEqual(1, result.returncode)
            self.assertIn("https://code.claude.com/docs/en/setup", result.stderr)

            result = run("--non-interactive", "--target=everything")
            self.assertEqual(1, result.returncode)
            self.assertIn("Unknown target", result.stderr)

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_both_reports_codex_failure_and_still_installs_claude(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            bin_dir = temp / "bin"
            bin_dir.mkdir()
            command_log = temp / "commands.log"
            for name in ("git", "node"):
                (bin_dir / name).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            (bin_dir / "npm").write_text(
                '#!/bin/sh\nprintf "npm %s\\n" "$*" >> "$COMMAND_LOG"\nexit 7\n',
                encoding="utf-8",
            )
            (bin_dir / "id").write_text(
                '#!/bin/sh\n[ "$1" = "-u" ] && { printf "0\\n"; exit 0; }\nexit 1\n',
                encoding="utf-8",
            )
            self._fake_claude_posix(bin_dir)
            for executable in bin_dir.iterdir():
                executable.chmod(0o755)
            result = subprocess.run(
                [
                    str(ROOT / "scripts" / "install-marketplace.sh"),
                    "--non-interactive",
                    "--target=both",
                ],
                cwd=ROOT,
                env=self._posix_environment(temp, bin_dir, command_log),
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertIn("Codex installation failed", result.stderr)
            self.assertNotIn("Claude Code installation failed", result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertIn("npm install --global @openai/codex@0.147.0", commands)
            self.assertIn(
                "claude plugin install mattpocock-skills@mattpocock --scope user",
                commands,
            )

    @unittest.skipUnless(os.name == "nt", "requires Windows PowerShell")
    def test_windows_installer_claude_target_uses_claude_plugin_commands(
        self,
    ) -> None:
        if not shutil.which("git"):
            self.skipTest("Git is required by the installer prerequisites")
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            command_log = temp / "commands.log"
            fake = temp / "claude.ps1"
            fake.write_text(
                "Add-Content -LiteralPath $env:COMMAND_LOG -Value ('claude ' + ($args -join ' '))\n"
                "switch ($args -join ' ') {\n"
                "  'plugin marketplace list --json' { Write-Output $env:CLAUDE_MARKETPLACES; exit 0 }\n"
                "  'plugin marketplace add ShinWeiPeng/skills' { exit 0 }\n"
                "  'plugin marketplace update mattpocock' { exit 0 }\n"
                "  'plugin install mattpocock-skills@mattpocock --scope user' { exit 0 }\n"
                "  'plugin list --json' { Write-Output '[{\"id\": \"mattpocock-skills@mattpocock\"}]'; exit 0 }\n"
                "}\n"
                "exit 1\n",
                encoding="utf-8",
            )

            def run(listing: str, claude: Path) -> subprocess.CompletedProcess[str]:
                command_log.write_text("", encoding="utf-8")
                return subprocess.run(
                    [
                        "powershell.exe",
                        "-NoLogo",
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(ROOT / "scripts" / "install-marketplace.ps1"),
                        "-NonInteractive",
                        "-Target",
                        "claude",
                        "-ClaudeCommand",
                        str(claude),
                    ],
                    env=os.environ
                    | {"COMMAND_LOG": str(command_log), "CLAUDE_MARKETPLACES": listing},
                    text=True,
                    capture_output=True,
                    check=False,
                )

            result = run("[]", fake)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertIn("claude plugin marketplace add ShinWeiPeng/skills", commands)
            self.assertIn(
                "claude plugin install mattpocock-skills@mattpocock --scope user",
                commands,
            )
            self.assertIn("Start a new Claude Code session", result.stdout)

            result = run(
                '[{"name":"mattpocock","source":"github","repo":"ShinWeiPeng/skills"}]',
                fake,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertIn("claude plugin marketplace update mattpocock", commands)
            self.assertNotIn("plugin marketplace add", commands)

            result = run(
                '[{"name":"mattpocock","source":"github","repo":"mattpocock/skills"}]',
                fake,
            )
            self.assertEqual(1, result.returncode)
            self.assertIn("conflicts with the required source", result.stderr)
            self.assertNotIn("plugin install", command_log.read_text(encoding="utf-8"))

            result = run("[]", temp / "missing-claude.exe")
            self.assertEqual(1, result.returncode)
            self.assertIn("https://code.claude.com/docs/en/setup", result.stderr)

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_claude_install_without_terminal_only_hints_discussion_picker_hook(
        self,
    ) -> None:
        # SPEC-0071 AC-009, AC-015: no question and no hook without a terminal.
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            bin_dir = temp / "bin"
            bin_dir.mkdir()
            (bin_dir / "git").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            self._fake_claude_posix(bin_dir)
            for executable in bin_dir.iterdir():
                executable.chmod(0o755)
            environment = self._posix_environment(temp, bin_dir, temp / "commands.log")
            environment["HOME"] = str(temp / "home")
            result = subprocess.run(
                [str(ROOT / "scripts" / "install-marketplace.sh"), "--non-interactive", "--target=claude"],
                cwd=ROOT,
                env=environment,
                stdin=subprocess.DEVNULL,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("discussion-picker-hook", result.stdout)
            self.assertFalse((temp / "home" / ".claude" / "settings.json").exists())

    @unittest.skipUnless(os.name == "nt", "requires Windows PowerShell")
    def test_windows_claude_install_without_terminal_only_hints_discussion_picker_hook(
        self,
    ) -> None:
        # SPEC-0071 AC-009, AC-015: no question and no hook for -NonInteractive.
        if not shutil.which("git"):
            self.skipTest("Git is required by the installer prerequisites")
        with tempfile.TemporaryDirectory() as temporary_directory:
            temp = Path(temporary_directory)
            fake = temp / "claude.ps1"
            fake.write_text(
                "switch ($args -join ' ') {\n"
                "  'plugin marketplace list --json' { Write-Output '[]'; exit 0 }\n"
                "  'plugin list --json' { Write-Output '[{\"id\": \"mattpocock-skills@mattpocock\"}]'; exit 0 }\n"
                "}\n"
                "exit 0\n",
                encoding="utf-8",
            )
            home = temp / "home"
            home.mkdir()
            result = subprocess.run(
                [
                    "powershell.exe", "-NoLogo", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", str(ROOT / "scripts" / "install-marketplace.ps1"),
                    "-NonInteractive", "-Target", "claude", "-ClaudeCommand", str(fake),
                ],
                env=os.environ | {"USERPROFILE": str(home), "HOME": str(home)},
                stdin=subprocess.DEVNULL,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("discussion-picker-hook", result.stdout)
            self.assertFalse((home / ".claude" / "settings.json").exists())

    def test_launchers_offer_discussion_picker_hook_from_the_same_checkout(self) -> None:
        # SPEC-0071 AC-012, AC-017: Claude only, from the cloned repository, never a download.
        for name in ("install-marketplace.ps1", "install-marketplace.sh"):
            with self.subTest(name=name):
                text = (ROOT / "scripts" / name).read_text(encoding="utf-8")
                self.assertIn("discussion-picker-hook", text)
                self.assertIn("offer", text)
                section = text[text.find("discussion-picker-hook") - 2000 :]
                self.assertNotIn("raw.githubusercontent.com", section)


if __name__ == "__main__":
    unittest.main()
