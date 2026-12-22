"""Multi-line CI steps fail on any failing line on Windows (SPEC-0072 AC-004).

Windows runners default to pwsh, which only reports the exit code of the last
native command in a multi-line ``run`` block, so earlier failures are hidden.
"""

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[5]
WORKFLOWS = ROOT / ".github/workflows"


def may_run_on_windows(job):
    runs_on = str(job.get("runs-on", ""))
    if "windows" in runs_on.lower():
        return True
    if "matrix.os" in runs_on:
        matrix = (job.get("strategy") or {}).get("matrix") or {}
        return any("windows" in str(value).lower() for value in matrix.get("os", []))
    return False


def unprotected_steps(workflow):
    """Return (job, step) names of Windows multi-line run steps not using bash."""
    default_shell = ((workflow.get("defaults") or {}).get("run") or {}).get("shell")
    found = []
    for job_id, job in (workflow.get("jobs") or {}).items():
        if not may_run_on_windows(job):
            continue
        job_shell = ((job.get("defaults") or {}).get("run") or {}).get(
            "shell", default_shell
        )
        for index, step in enumerate(job.get("steps") or []):
            command = step.get("run")
            if not isinstance(command, str) or "\n" not in command.strip():
                continue
            shell = str(step.get("shell", job_shell) or "")
            if shell.split()[:1] != ["bash"]:
                found.append((job_id, step.get("name", f"step {index + 1}")))
    return found


class WorkflowShellTests(unittest.TestCase):
    def test_detects_a_hidden_multi_line_windows_step(self):
        workflow = {
            "jobs": {
                "check": {
                    "runs-on": "${{ matrix.os }}",
                    "strategy": {"matrix": {"os": ["ubuntu-latest", "windows-latest"]}},
                    "steps": [
                        {"name": "two commands", "run": "python a.py\npython b.py\n"},
                        {"name": "one command", "run": "python a.py"},
                        {"name": "bash", "shell": "bash", "run": "a\nb\n"},
                    ],
                },
                "linux": {
                    "runs-on": "ubuntu-latest",
                    "steps": [{"name": "linux only", "run": "a\nb\n"}],
                },
            }
        }
        self.assertEqual([("check", "two commands")], unprotected_steps(workflow))

    def test_repository_workflows_fail_on_any_failing_line(self):
        paths = sorted(WORKFLOWS.glob("*.yml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(workflow=path.name):
                workflow = yaml.safe_load(path.read_text(encoding="utf-8"))
                self.assertEqual([], unprotected_steps(workflow))


if __name__ == "__main__":
    unittest.main()
