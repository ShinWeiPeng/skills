"""Python Lint and Typecheck entrypoint and its CI job (SPEC-0085)."""

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[5]
CHECK = ROOT / ".github/scripts/check_python.py"
LINT_WORKFLOW = ROOT / ".github/workflows/lint.yml"
REQUIREMENTS = ROOT / ".github/requirements-lint.txt"
TOOLS_INSTALLED = all(importlib.util.find_spec(name) is not None for name in ("ruff", "mypy"))

CLEAN = 'def greet(name: str) -> str:\n    return f"hello {name}"\n'


@unittest.skipUnless(TOOLS_INSTALLED, "ruff and mypy are not installed")
class CheckPythonTests(unittest.TestCase):
    """Run the entrypoint against a temporary Git repository (SPEC-0085 AC-003)."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copyfile(ROOT / "pyproject.toml", self.root / "pyproject.toml")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def track(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        subprocess.run(["git", "-C", str(self.root), "add", relative], check=True)

    def check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CHECK), "--root", str(self.root)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_clean_parts_pass_even_with_same_named_modules(self) -> None:
        self.track("first/scripts/install.py", CLEAN)
        self.track("second/scripts/install.py", CLEAN)

        result = self.check()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_each_same_named_module_is_checked_on_its_own(self) -> None:
        # Identical copies: mypy's cache must not report one under the other's path.
        self.track("first/scripts/install.py", 'count: int = "one"\n')
        self.track("second/scripts/install.py", 'count: int = "one"\n')
        (self.root / "pyproject.toml").write_text(
            '[tool.mypy]\nmypy_path = ["$MYPY_CONFIG_FILE_DIR/first/scripts"]\n',
            encoding="utf-8",
        )

        result = self.check()

        self.assertNotEqual(result.returncode, 0)
        output = result.stdout.replace("\\", "/")
        self.assertIn("first/scripts/install.py:1:", output)
        self.assertIn("second/scripts/install.py:1:", output)

    def test_lint_problem_fails_and_names_part_and_file(self) -> None:
        self.track("first/clean.py", CLEAN)
        self.track("second/lint_problem.py", "import os\n" + CLEAN)

        result = self.check()

        self.assertNotEqual(result.returncode, 0)
        output = result.stdout + result.stderr
        self.assertIn("second", output)
        self.assertIn("lint_problem.py", output)

    def test_type_error_fails_and_names_part_and_file(self) -> None:
        self.track("first/clean.py", CLEAN)
        self.track("third/type_problem.py", 'count: int = "three"\n')

        result = self.check()

        self.assertNotEqual(result.returncode, 0)
        output = result.stdout + result.stderr
        self.assertIn("third", output)
        self.assertIn("type_problem.py", output)

    def test_leaves_no_tool_cache_in_the_repository(self) -> None:
        self.track("first/tests/test_clean.py", CLEAN)

        self.check()

        caches = [path for name in (".ruff_cache", ".mypy_cache") for path in self.root.rglob(name)]
        self.assertEqual(caches, [])


class LintWorkflowTests(unittest.TestCase):
    """The CI job runs the same entrypoint (SPEC-0085 AC-004)."""

    def setUp(self) -> None:
        self.workflow = yaml.safe_load(LINT_WORKFLOW.read_text(encoding="utf-8"))

    def test_runs_on_every_pull_request_and_main_push(self) -> None:
        # PyYAML reads the bare key "on" as the boolean True.
        triggers = self.workflow[True]
        self.assertIn("pull_request", triggers)
        self.assertEqual(triggers["push"]["branches"], ["main"])

    def test_one_job_on_ubuntu_with_python_313_runs_the_entrypoint(self) -> None:
        jobs = list(self.workflow["jobs"].values())
        self.assertEqual(len(jobs), 1)
        job = jobs[0]
        self.assertEqual(job["runs-on"], "ubuntu-latest")
        steps = job["steps"]
        versions = [
            step["with"]["python-version"]
            for step in steps
            if str(step.get("uses", "")).startswith("actions/setup-python")
        ]
        self.assertEqual(versions, ["3.13"])
        commands = "\n".join(str(step.get("run", "")) for step in steps)
        self.assertIn("pip install -r .github/requirements-lint.txt", commands)
        self.assertIn("python .github/scripts/check_python.py", commands)
        self.assertIn("test_check_python.py", commands)

    def test_tool_versions_are_pinned(self) -> None:
        pins = {
            line.split("==")[0]: line.split("==")[1]
            for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
            if "==" in line
        }
        self.assertIn("ruff", pins)
        self.assertIn("mypy", pins)


class ReadmeTests(unittest.TestCase):
    """The README says how to run the checks (SPEC-0085 AC-003)."""

    def test_readme_explains_how_to_run_the_checks(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("pip install -r .github/requirements-lint.txt", readme)
        self.assertIn("python .github/scripts/check_python.py", readme)


if __name__ == "__main__":
    unittest.main()
