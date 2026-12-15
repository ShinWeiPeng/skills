"""Linux launchers must be executable in Git, the mode a clone or repository ZIP keeps."""

from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[5]
LAUNCHERS = {
    "doc-coauthoring": [
        "Install Doc Coauthoring.desktop",
        "Install Doc Coauthoring.sh",
        "scripts/install-gui.sh",
    ],
    "working-backwards": [
        "Install Working Backwards.desktop",
        "Install Working Backwards.sh",
        "scripts/install-gui.sh",
    ],
    "governed-engineering-skills": [
        "Install Governed Engineering Skills.desktop",
        "Install Governed Engineering Skills.sh",
        "scripts/install-marketplace-gui.sh",
        "scripts/install-marketplace.sh",
    ],
}


class LinuxLauncherModeTests(unittest.TestCase):
    def test_launchers_are_tracked_executable(self):
        # Desktop file managers refuse a non-executable .desktop entry, so the
        # double-click installer silently opens nothing.
        git = shutil.which("git")
        if not git or not (ROOT / ".git").exists():
            self.skipTest("Git checkout unavailable")
        paths = [f"{package}/{name}" for package, names in LAUNCHERS.items() for name in names]
        listing = subprocess.run(
            [git, "ls-files", "-s", "-z", "--", *paths],
            cwd=ROOT,
            capture_output=True,
            check=True,
        ).stdout.decode("utf-8")
        modes = {}
        for entry in filter(None, listing.split("\0")):
            meta, path = entry.split("\t", 1)
            modes[path] = meta.split(" ", 1)[0]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(modes.get(path), "100755")


if __name__ == "__main__":
    unittest.main()
