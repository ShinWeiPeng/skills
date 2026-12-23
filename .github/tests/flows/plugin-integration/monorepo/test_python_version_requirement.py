"""Every user entry point refuses Python older than 3.11 with a clear message (SPEC-0087)."""

import ast
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
REQUIRED = "Python 3.11 or newer is required"
DOWNLOAD = "https://www.python.org/downloads/"
INSTALLERS = {
    "doc-coauthoring": ROOT / "doc-coauthoring/scripts/install.py",
    "working-backwards": ROOT / "working-backwards/scripts/install.py",
    "discussion-picker-hook": ROOT / "discussion-picker-hook/scripts/install.py",
}
POSIX_LAUNCHERS = {
    "doc-coauthoring": ROOT / "doc-coauthoring/Install Doc Coauthoring.sh",
    "working-backwards": ROOT / "working-backwards/Install Working Backwards.sh",
}
WINDOWS_LAUNCHERS = {
    "doc-coauthoring": ROOT / "doc-coauthoring/scripts/install.ps1",
    "working-backwards": ROOT / "working-backwards/scripts/install.ps1",
}
READMES = {
    "doc-coauthoring": ROOT / "doc-coauthoring/README.md",
    "working-backwards": ROOT / "working-backwards/README.md",
}


def emulated_probe(version):
    """Python code that runs the launcher's own probe (argv[2]) as if on this version."""
    return f"import sys; sys.version_info = {version!r}; exec(sys.argv[2])"


def posix_python(version, name):
    """A fake interpreter: the real probe sees `version`; a real run only reports itself."""
    real = Path(sys.executable).as_posix()
    return (
        "#!/bin/sh\n"
        'if [ "$1" = "-c" ]; then\n'
        f'  exec "{real}" -c "{emulated_probe(version)}" "$@"\n'
        "fi\n"
        f'echo "{name} ran $*"\n'
    )


PYTHON_3_9 = (3, 9, 6, "final", 0)
PYTHON_3_10 = (3, 10, 12, "final", 0)
PYTHON_3_12 = (3, 12, 3, "final", 0)


def posix_shell():
    shell = Path("C:/Program Files/Git/bin/bash.exe") if os.name == "nt" else shutil.which("sh")
    return shell if shell and Path(shell).exists() else None


class PythonVersionRequirementTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".test-tmp").mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="python-version-", dir=ROOT / ".test-tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_installers_stop_on_old_python_before_touching_the_home(self):
        arguments = {
            "doc-coauthoring": ["install", "--target", "both", "--source", "doc-coauthoring"],
            "working-backwards": ["install", "--source", "working-backwards"],
            "discussion-picker-hook": ["install"],
        }
        for name, installer in INSTALLERS.items():
            with self.subTest(name):
                home = self.root / name
                home.mkdir()
                argv = [str(installer), *arguments[name], "--home", str(home)]
                code = (
                    "import runpy, sys\n"
                    "sys.version_info = (3, 10, 0, 'final', 0)\n"
                    f"sys.argv = {argv!r}\n"
                    f"runpy.run_path({str(installer)!r}, run_name='__main__')\n"
                )
                result = subprocess.run(
                    [sys.executable, "-c", code],
                    cwd=ROOT,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(REQUIRED + " (found 3.10.0)", result.stderr)
                self.assertIn(DOWNLOAD, result.stderr)
                self.assertEqual(list(home.iterdir()), [])

    def test_installers_stay_readable_by_python_3_9(self):
        # The version check can only run if old Python can read the whole file.
        for name, installer in INSTALLERS.items():
            with self.subTest(name):
                ast.parse(installer.read_text(encoding="utf-8"), feature_version=(3, 9))
        with self.assertRaises(SyntaxError):
            ast.parse("match value:\n    case _:\n        pass\n", feature_version=(3, 9))

    def fake_commands(self, name, commands):
        binary = self.root / ("bin-" + name)
        binary.mkdir()
        # The launcher needs dirname; give it no other program from the system path.
        commands = {"dirname": '#!/bin/sh\nexec /usr/bin/dirname "$@"\n', **commands}
        for command, text in commands.items():
            path = binary / command
            path.write_text(text, encoding="utf-8", newline="\n")
            path.chmod(0o755)
        return binary

    def run_posix_launcher(self, launcher, binary):
        shell = posix_shell()
        if shell is None:
            self.skipTest("No POSIX shell available")
        return subprocess.run(
            [str(shell), str(launcher), "list"],
            cwd=self.root,
            env=dict(os.environ, PATH=str(binary)),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_posix_launchers_find_a_versioned_python_when_python3_is_old(self):
        for name, launcher in POSIX_LAUNCHERS.items():
            with self.subTest(name):
                binary = self.fake_commands(
                    name,
                    {
                        "python3": posix_python(PYTHON_3_10, "python3"),
                        "python": posix_python(PYTHON_3_9, "python"),
                        "python3.12": posix_python(PYTHON_3_12, "python3.12"),
                    },
                )
                result = self.run_posix_launcher(launcher, binary)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("python3.12 ran", result.stdout)
                self.assertIn("install.py list", result.stdout)

    def test_posix_launchers_explain_when_every_python_is_old(self):
        names = ["python3", "python", "python3.14", "python3.13", "python3.12", "python3.11"]
        for name, launcher in POSIX_LAUNCHERS.items():
            with self.subTest(name):
                binary = self.fake_commands(
                    name, {command: posix_python(PYTHON_3_10, command) for command in names}
                )
                result = self.run_posix_launcher(launcher, binary)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(REQUIRED, result.stderr)
                self.assertIn(DOWNLOAD, result.stderr)

    @unittest.skipUnless(os.name == "nt", "Windows launchers require PowerShell")
    def test_windows_launchers_refuse_python_3_10(self):
        for name, launcher in WINDOWS_LAUNCHERS.items():
            with self.subTest(name):
                binary = self.root / ("windows-bin-" + name)
                binary.mkdir()
                # Runs the launcher's real probe as Python 3.10 would see it.
                (binary / "python3.cmd").write_text(
                    f'@"{sys.executable}" -c "{emulated_probe(PYTHON_3_10)}" %*\n',
                    encoding="utf-8",
                )
                result = subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(launcher),
                        "list",
                    ],
                    cwd=self.root,
                    env=dict(os.environ, PATH=str(binary)),
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(REQUIRED, result.stdout)
                self.assertIn(DOWNLOAD, result.stdout)

    def test_readmes_promise_python_3_11(self):
        for name, readme in READMES.items():
            with self.subTest(name):
                text = readme.read_text(encoding="utf-8")
                self.assertIn("Python 3.11", text[:2000])
                self.assertNotIn("3.9", text, f"{readme} still mentions Python 3.9")


if __name__ == "__main__":
    unittest.main()
