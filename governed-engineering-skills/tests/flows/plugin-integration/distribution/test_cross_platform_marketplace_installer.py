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


class _CaseSensitiveConfigParser(configparser.ConfigParser):
    """Keep desktop entry keys such as ``Exec`` in their original case."""

    def optionxform(self, optionstr: str) -> str:
        return optionstr


class CrossPlatformMarketplaceInstallerTests(unittest.TestCase):
    def test_linux_desktop_launcher_uses_freedesktop_terminal_contract(self) -> None:
        desktop_launcher = ROOT / "Install Governed Engineering Skills.desktop"
        gui_launcher = ROOT / "scripts" / "install-marketplace-gui.sh"

        self.assertTrue(desktop_launcher.is_file(), desktop_launcher)
        self.assertTrue(gui_launcher.is_file(), gui_launcher)
        parser = _CaseSensitiveConfigParser(interpolation=None)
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
        self.assertIs(True, providers["claude"]["automatic_cli_install"])
        self.assertEqual(
            {
                "linux": "https://claude.ai/install.sh",
                "windows": "https://claude.ai/install.ps1",
            },
            providers["claude"]["installer_scripts"],
        )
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
        self.assertIn("https://claude.ai/install.sh", linux_text)
        self.assertIn("https://claude.ai/install.ps1", windows_text)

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

            result = run("--non-interactive", "--target=everything")
            self.assertEqual(1, result.returncode)
            self.assertIn("Unknown target", result.stderr)

    # Tools the Linux installer and the fake official installer use; linked into an
    # isolated PATH so curl and wget can be present or absent on purpose.
    _POSIX_TOOLS = (
        "awk", "bash", "cat", "chmod", "cp", "dirname", "grep", "head",
        "mkdir", "mktemp", "rm", "sed", "tr", "wc",
    )

    def _isolated_claude_cli_host(self, temp: Path, *, downloader: str | None) -> tuple[Path, dict]:
        bin_dir = temp / "bin"
        bin_dir.mkdir()
        home = temp / "home"
        home.mkdir()
        log = temp / "commands.log"
        log.write_text("", encoding="utf-8")
        for tool in self._POSIX_TOOLS:
            source = shutil.which(tool)
            if source is None:
                self.fail(tool)
            (bin_dir / tool).symlink_to(source)
        (bin_dir / "git").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        # The fake Claude CLI is not on PATH; the fake official installer copies it
        # to ~/.local/bin/claude, where a real native install lands.
        fake_claude_dir = temp / "fake-claude"
        fake_claude_dir.mkdir()
        self._fake_claude_posix(fake_claude_dir)
        (fake_claude_dir / "claude").chmod(0o755)
        (temp / "official-install.sh").write_text(
            'printf "official-installer\\n" >> "$COMMAND_LOG"\n'
            '[ -z "${OFFICIAL_INSTALL_EXIT:-}" ] || exit "$OFFICIAL_INSTALL_EXIT"\n'
            '[ -n "${OFFICIAL_INSTALL_SKIP:-}" ] && exit 0\n'
            'mkdir -p "$HOME/.local/bin"\n'
            f'cp "{fake_claude_dir / "claude"}" "$HOME/.local/bin/claude"\n',
            encoding="utf-8",
        )
        if downloader == "curl":
            (bin_dir / "curl").write_text(
                "#!/bin/sh\n"
                'printf "curl %s\\n" "$*" >> "$COMMAND_LOG"\n'
                '[ -z "${DOWNLOAD_EXIT:-}" ] || exit "$DOWNLOAD_EXIT"\n'
                'while [ "$#" -gt 0 ]; do [ "$1" = "-o" ] && out=$2; shift; done\n'
                'cat "$OFFICIAL_INSTALLER" > "$out"\n',
                encoding="utf-8",
            )
        elif downloader == "wget":
            (bin_dir / "wget").write_text(
                "#!/bin/sh\n"
                'printf "wget %s\\n" "$*" >> "$COMMAND_LOG"\n'
                'cat "$OFFICIAL_INSTALLER" > "$3"\n',
                encoding="utf-8",
            )
        for name in ("id", "apt-get", "dnf"):
            (bin_dir / name).write_text(
                "#!/bin/sh\n"
                '[ "$1" = "-u" ] && { printf "0\\n"; exit 0; }\n'
                f'printf "{name} %s\\n" "$*" >> "$COMMAND_LOG"\n',
                encoding="utf-8",
            )
        for executable in bin_dir.iterdir():
            if not executable.is_symlink():
                executable.chmod(0o755)
        environment = {
            "PATH": str(bin_dir),
            "HOME": str(home),
            "COMMAND_LOG": str(log),
            "CLAUDE_MARKETPLACES": "[]",
            "OFFICIAL_INSTALLER": str(temp / "official-install.sh"),
            "TMPDIR": str(temp),
            "LANG": "C",
        }
        return log, environment

    def _run_claude_target(self, environment: dict) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(ROOT / "scripts" / "install-marketplace.sh"), "--non-interactive", "--target=claude"],
            cwd=ROOT,
            env=environment,
            stdin=subprocess.DEVNULL,
            text=True,
            capture_output=True,
            check=False,
        )

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_installs_missing_claude_cli_then_the_plugin(self) -> None:
        # SPEC-0068 REQ-008, AC-007.
        for downloader in ("curl", "wget"):
            with self.subTest(downloader=downloader), tempfile.TemporaryDirectory() as directory:
                temp = Path(directory)
                log, environment = self._isolated_claude_cli_host(temp, downloader=downloader)
                result = self._run_claude_target(environment)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                commands = log.read_text(encoding="utf-8")
                self.assertIn(f"{downloader} ", commands)
                self.assertIn("https://claude.ai/install.sh", commands)
                self.assertLess(
                    commands.index("official-installer"),
                    commands.index("claude plugin marketplace add ShinWeiPeng/skills"),
                )
                self.assertIn(
                    "claude plugin install mattpocock-skills@mattpocock --scope user", commands
                )
                self.assertNotIn("apt-get", commands)
                self.assertIn("Installing Claude Code with the official installer", result.stdout)
                self.assertIn("Open a new terminal to run 'claude' directly", result.stdout)
                self.assertEqual([], list(temp.glob("claude-install.*")))

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_reports_claude_cli_install_failures(self) -> None:
        # SPEC-0068 REQ-008, AC-007.
        cases = (
            ({"DOWNLOAD_EXIT": "22"}, "Could not download the Claude Code installer"),
            ({"OFFICIAL_INSTALL_EXIT": "5"}, "failed with exit code 5"),
            ({"OFFICIAL_INSTALL_SKIP": "1"}, "found neither on PATH nor at"),
        )
        for extra, message in cases:
            with self.subTest(message=message), tempfile.TemporaryDirectory() as directory:
                temp = Path(directory)
                log, environment = self._isolated_claude_cli_host(temp, downloader="curl")
                result = self._run_claude_target(environment | extra)
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn(message, result.stderr)
                self.assertIn("Claude Code installation failed", result.stderr)
                if "DOWNLOAD_EXIT" in extra or "OFFICIAL_INSTALL_EXIT" in extra:
                    self.assertIn("https://code.claude.com/docs/en/setup", result.stderr)
                self.assertNotIn("plugin install", log.read_text(encoding="utf-8"))
                self.assertEqual([], list(temp.glob("claude-install.*")))

    @unittest.skipUnless(os.name == "posix", "requires a POSIX shell host")
    def test_linux_installer_adds_curl_when_no_downloader_exists(self) -> None:
        # SPEC-0068 REQ-008, AC-007: the fake package manager installs nothing, so the
        # run stops after asking for curl.
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            log, environment = self._isolated_claude_cli_host(temp, downloader=None)
            result = self._run_claude_target(environment)
            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            commands = log.read_text(encoding="utf-8")
            self.assertRegex(commands, r"(apt-get|dnf) install -y git curl\n")
            self.assertIn("curl or wget is required", result.stderr)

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

            def run(
                listing: str, claude: Path, installer: Path | None = None
            ) -> subprocess.CompletedProcess[str]:
                command_log.write_text("", encoding="utf-8")
                installer_arguments = (
                    ["-ClaudeInstallerScript", str(installer)] if installer else []
                )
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
                        *installer_arguments,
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

            # SPEC-0068 REQ-008, AC-007: a missing CLI is installed by the official
            # installer, then the same run installs the Plugin.
            installed = temp / "installed" / "claude.ps1"
            official = temp / "official-install.ps1"
            official.write_text(
                "Add-Content -LiteralPath $env:COMMAND_LOG -Value 'official-installer'\n"
                f"New-Item -ItemType Directory -Force -Path '{installed.parent}' | Out-Null\n"
                f"Copy-Item -LiteralPath '{fake}' -Destination '{installed}'\n"
                "exit 0\n",
                encoding="utf-8",
            )
            result = run("[]", installed, official)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            commands = command_log.read_text(encoding="utf-8")
            self.assertLess(
                commands.index("official-installer"),
                commands.index("claude plugin marketplace add ShinWeiPeng/skills"),
            )
            self.assertIn("Installing Claude Code with the official installer", result.stdout)

            failing = temp / "failing-install.ps1"
            failing.write_text("exit 3\n", encoding="utf-8")
            result = run("[]", temp / "missing-claude.exe", failing)
            self.assertEqual(1, result.returncode)
            self.assertIn("failed with exit code 3", result.stderr)
            self.assertIn("https://code.claude.com/docs/en/setup", result.stderr)
            # SPEC-0084 AC-002: the whole message stays on one line, whatever the
            # path length or console width, with no PowerShell error formatting.
            message = (
                "Install Claude Code from https://code.claude.com/docs/en/setup, "
                "open a new terminal, then rerun this installer."
            )
            self.assertTrue(
                any(message in line for line in result.stderr.splitlines()),
                result.stderr,
            )
            self.assertNotIn("CategoryInfo", result.stderr)
            self.assertNotIn("FullyQualifiedErrorId", result.stderr)
            self.assertNotIn("plugin install", command_log.read_text(encoding="utf-8"))

            silent = temp / "silent-install.ps1"
            silent.write_text("exit 0\n", encoding="utf-8")
            result = run("[]", temp / "missing-claude.exe", silent)
            self.assertEqual(1, result.returncode)
            self.assertIn("found neither on PATH nor at", result.stderr)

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

    @unittest.skipUnless(os.name == "posix", "requires a POSIX pseudo-terminal")
    def test_linux_interactive_menu_names_cli_and_reports_installed_hook(self) -> None:
        # SPEC-0068 REQ-009, REQ-010, AC-008, AC-009.
        import pty
        import select

        hook_installer = ROOT.parent / "discussion-picker-hook" / "scripts" / "install.py"
        if not hook_installer.is_file():
            self.skipTest("discussion-picker-hook is not beside this package")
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
            subprocess.run(
                [shutil.which("python3") or "python3", str(hook_installer), "install", "--home", environment["HOME"]],
                check=True,
                capture_output=True,
            )
            settings = temp / "home" / ".claude" / "settings.json"
            before = settings.read_bytes()

            controller, terminal = pty.openpty()
            process = subprocess.Popen(
                [str(ROOT / "scripts" / "install-marketplace.sh")],
                cwd=ROOT,
                env=environment,
                stdin=terminal,
                stdout=terminal,
                stderr=terminal,
                close_fds=True,
            )
            os.close(terminal)
            output = b""
            answered = False
            try:
                while True:
                    ready, _, _ = select.select([controller], [], [], 20)
                    if not ready:
                        self.fail("installer stopped producing output: " + output.decode(errors="replace"))
                    try:
                        chunk = os.read(controller, 4096)
                    except OSError:
                        break
                    if not chunk:
                        break
                    output += chunk
                    if not answered and b"Choose 1, 2 or 3" in output:
                        os.write(controller, b"2\n")
                        answered = True
            finally:
                os.close(controller)
                status = process.wait(timeout=20)
            text = output.decode(errors="replace")
            self.assertEqual(0, status, text)
            self.assertIn("2) Claude Code + CLI", text)
            self.assertIn("READY: mattpocock-skills", text)
            self.assertIn("discussion-picker-hook is already installed: ", text)
            self.assertIn(str(settings), text)
            self.assertNotIn("[y/N]", text)
            self.assertEqual(before, settings.read_bytes())

    def test_windows_menu_names_claude_code_and_cli(self) -> None:
        # SPEC-0068 REQ-009, AC-008: Windows shares the menu text.
        text = (ROOT / "scripts" / "install-marketplace.ps1").read_text(encoding="utf-8")
        self.assertIn("'  2) Claude Code + CLI'", text)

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
