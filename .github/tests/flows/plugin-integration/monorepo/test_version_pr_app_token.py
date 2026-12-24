"""Version jobs push and open Version PRs as a GitHub App (SPEC-0076).

Pull requests opened with the default ``GITHUB_TOKEN`` get check suites with no
jobs. Every package version job therefore exchanges a short-lived GitHub App
token, uses it for checkout, pushes and ``gh``, and fails closed when the App
settings are missing.
"""

import os
import shutil
import subprocess
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[5]
WORKFLOWS = ROOT / ".github/workflows"
SETUP_DOC = ROOT / ".github/RELEASE-APP.md"
PACKAGE_WORKFLOWS = ("release.yml", "doc-coauthoring.yml", "working-backwards.yml")
APP_ID = "${{ vars.RELEASE_APP_ID }}"
PRIVATE_KEY = "${{ secrets.RELEASE_APP_PRIVATE_KEY }}"
APP_TOKEN = "${{ steps.app-token.outputs.token }}"


def version_job(name):
    workflow = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    for job_id, job in workflow["jobs"].items():
        for step in job.get("steps") or []:
            if "package_release.py version" in str(step.get("run", "")):
                return job_id, job
    raise AssertionError(name + " has no version job")


def step_index(steps, predicate, label):
    for index, step in enumerate(steps):
        if predicate(step):
            return index
    raise AssertionError("missing step: " + label)


def bash_executable():
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            for parent in Path(git).resolve().parents[:3]:
                for candidate in (parent / "bin/bash.exe", parent / "usr/bin/bash.exe"):
                    if candidate.exists():
                        return str(candidate)
        return None
    return shutil.which("bash")


class VersionJobAppTokenTests(unittest.TestCase):
    def test_version_jobs_use_the_app_token_for_checkout_and_gh(self):
        for name in PACKAGE_WORKFLOWS:
            with self.subTest(workflow=name):
                _, job = version_job(name)
                steps = job["steps"]
                token_at = step_index(
                    steps,
                    lambda s: str(s.get("uses", "")).startswith(
                        "actions/create-github-app-token@"
                    ),
                    "create-github-app-token",
                )
                token_step = steps[token_at]
                self.assertEqual("app-token", token_step.get("id"))
                self.assertEqual(APP_ID, token_step["with"]["app-id"])
                self.assertEqual(PRIVATE_KEY, token_step["with"]["private-key"])
                checkout_at = step_index(
                    steps,
                    lambda s: str(s.get("uses", "")).startswith("actions/checkout@"),
                    "checkout",
                )
                self.assertLess(token_at, checkout_at)
                self.assertEqual(APP_TOKEN, steps[checkout_at]["with"]["token"])
                release_steps = [
                    s for s in steps if "package_release.py" in str(s.get("run", ""))
                ]
                self.assertEqual(2, len(release_steps))
                for step in release_steps:
                    self.assertEqual(APP_TOKEN, step["env"]["GH_TOKEN"])

    def test_version_jobs_never_fall_back_to_the_default_token(self):
        for name in PACKAGE_WORKFLOWS:
            with self.subTest(workflow=name):
                _, job = version_job(name)
                text = yaml.safe_dump(job)
                self.assertNotIn("GITHUB_TOKEN", text)
                self.assertNotIn("github.token", text)
                self.assertNotIn("GH_TOKEN", str(job.get("env", {})))

    def test_missing_app_settings_fail_before_the_token_exchange(self):
        bash = bash_executable()
        if bash is None:
            self.skipTest("bash is unavailable")
        for name in PACKAGE_WORKFLOWS:
            _, job = version_job(name)
            steps = job["steps"]
            check_at = step_index(
                steps,
                lambda s: "RELEASE_APP_PRIVATE_KEY" in str(s.get("env", {}))
                and "run" in s,
                "App settings check",
            )
            token_at = step_index(
                steps, lambda s: s.get("id") == "app-token", "app-token"
            )
            self.assertLess(check_at, token_at)
            check = steps[check_at]
            self.assertEqual("bash", check.get("shell"))
            self.assertEqual(APP_ID, check["env"]["RELEASE_APP_ID"])
            self.assertEqual(PRIVATE_KEY, check["env"]["RELEASE_APP_PRIVATE_KEY"])
            cases = (
                ("", "", 1, ["RELEASE_APP_ID", "RELEASE_APP_PRIVATE_KEY"]),
                ("123", "", 1, ["RELEASE_APP_PRIVATE_KEY"]),
                ("", "key", 1, ["RELEASE_APP_ID"]),
                ("123", "key", 0, []),
            )
            for app_id, key, code, missing in cases:
                with self.subTest(workflow=name, app_id=bool(app_id), key=bool(key)):
                    environment = dict(os.environ)
                    environment.update(
                        RELEASE_APP_ID=app_id, RELEASE_APP_PRIVATE_KEY=key
                    )
                    result = subprocess.run(
                        [bash, "-e", "-c", check["run"]],
                        check=False,
                        env=environment,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(code, result.returncode, result.stdout)
                    for setting in missing:
                        self.assertIn(setting, result.stdout)
                    if code == 0:
                        self.assertNotIn("::error", result.stdout)


class SetupDocumentTests(unittest.TestCase):
    def test_setup_document_lists_permissions_scope_and_settings(self):
        text = SETUP_DOC.read_text(encoding="utf-8")
        for required in (
            "Contents",
            "Pull requests",
            "Read and write",
            "Only select repositories",
            "RELEASE_APP_ID",
            "RELEASE_APP_PRIVATE_KEY",
            "Repository variable",
            "Repository secret",
        ):
            self.assertIn(required, text)

    def test_root_readme_links_the_setup_document(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("(.github/RELEASE-APP.md)", readme)


if __name__ == "__main__":
    unittest.main()
