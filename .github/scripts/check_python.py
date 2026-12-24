"""Run ruff and mypy on every Git-tracked Python file, one part at a time.

A part is a top-level folder of the repository, such as ``doc-coauthoring``.
mypy runs once per folder, so two scripts with the same file name in
different folders never stop it. Settings come from the root ``pyproject.toml``.
Tool caches go to a temporary folder, never into the repository.

Usage: python .github/scripts/check_python.py [--root DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path, PurePosixPath

DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def short_digest(text: str) -> str:
    """Return a short, stable folder name for ``text``."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def cache_folder(root: Path) -> Path:
    """Return a per-repository cache folder outside the repository."""
    return Path(tempfile.gettempdir()) / "check_python" / short_digest(str(root))


def tracked_python_files(root: Path) -> list[PurePosixPath]:
    """Return the repository's tracked ``.py`` files, relative to ``root``."""
    listing = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", "*.py"],
        capture_output=True,
        check=True,
    )
    names = listing.stdout.decode("utf-8").split("\0")
    return sorted(PurePosixPath(name) for name in names if name)


def group_by_part(files: list[PurePosixPath]) -> dict[str, list[PurePosixPath]]:
    """Group files by top-level folder; files at the root form the part ``.``."""
    parts: dict[str, list[PurePosixPath]] = defaultdict(list)
    for file in files:
        parts[file.parts[0] if len(file.parts) > 1 else "."].append(file)
    return dict(sorted(parts.items()))


def run_tool(root: Path, command: list[str]) -> tuple[int, str]:
    """Run one tool from ``root`` and return its exit code and output."""
    result = subprocess.run(
        [sys.executable, "-m", *command],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return result.returncode, (result.stdout + result.stderr).strip()


def check_part(root: Path, part: str, files: list[PurePosixPath]) -> bool:
    """Run ruff on the part, then mypy on each of its folders; report problems."""
    clean = True
    cache = cache_folder(root)
    names = [str(file) for file in files]
    code, output = run_tool(
        root,
        [
            "ruff",
            "check",
            "--quiet",
            "--output-format",
            "concise",
            "--cache-dir",
            str(cache / "ruff"),
            *names,
        ],
    )
    if code != 0:
        clean = False
        print(f"[{part}] ruff found problems:\n{output}\n")

    folders: dict[PurePosixPath, list[str]] = defaultdict(list)
    for file in files:
        folders[file.parent].append(str(file))
    for folder, folder_files in sorted(folders.items()):
        code, output = run_tool(
            root,
            [
                "mypy",
                "--no-error-summary",
                "--follow-imports=silent",
                "--cache-dir",
                # One cache per folder: identical copies must not share results.
                str(cache / "mypy" / short_digest(str(folder))),
                *folder_files,
            ],
        )
        if code != 0:
            clean = False
            print(f"[{part}] mypy found errors in {folder}:\n{output}\n")
    return clean


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    root = parser.parse_args(argv).root.resolve()

    parts = group_by_part(tracked_python_files(root))
    failed = [part for part, files in parts.items() if not check_part(root, part, files)]
    if failed:
        print(f"Python checks FAILED in: {', '.join(failed)}")
        return 1
    print(f"Python checks PASSED: {len(parts)} parts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
