#!/usr/bin/env python3
"""Install, remove, check or offer the discussion-picker-hook Claude Code prompt hook."""

from __future__ import annotations

import sys

# Keep this file readable by Python 3.9 so that an older Python reaches this check,
# before any other import, and gets a clear message instead of a traceback.
# The check exists for Pythons older than the lint target, hence the noqa.
if sys.version_info < (3, 11):  # noqa: UP036
    found = ".".join(str(part) for part in sys.version_info[:3])
    sys.exit(
        f"Python 3.11 or newer is required (found {found}). Install it from "
        "https://www.python.org/downloads/ and run this installer again."
    )

import argparse
import json
import os
import stat
import tempfile
from pathlib import Path

NAME = "discussion-picker-hook"
HOOK_EVENT = "UserPromptSubmit"
# Plain ASCII and no single quotes: identical output from sh, Git Bash and PowerShell.
HOOK_TEXT = (
    "[discussion-picker-hook] (1) For every software-engineering request in this "
    "message, including discussion, explanation, diagnosis, review and code changes, "
    "invoke the mattpocock-skills:ask-matt skill first and follow its workflow (SPEC "
    "discussion, user confirmation, and the explicit execution phrase before product "
    "changes); skip this for messages that are not engineering work. (2) At the start "
    "of each new discussion (the first message of a session or a new topic), first ask "
    "the user which skill to use: working-backwards, mattpocock-skills:ask-matt, or "
    "doc-coauthoring."
)
HOOK_COMMAND = "echo '" + HOOK_TEXT + "'"
# Every command string a released version has written; used to find our own hook.
KNOWN_HOOK_COMMANDS = {HOOK_COMMAND}
# Hand-written ask-matt reminders this hook replaces; removed only on an exact match.
LEGACY_ASK_MATT_COMMANDS = {
    (
        'printf %s \'{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit",'
        '"additionalContext":"Reminder (user hook): for every software-engineering '
        "request in this message, including discussion, explanation, diagnosis, review and "
        "code changes, invoke the mattpocock-skills:ask-matt skill first and follow its "
        "workflow (SPEC discussion, user confirmation, and an explicit \u958b\u59cb\u57f7\u884c before "
        "product changes). Skip only for messages that are not engineering work.\"}}'"
    ),
}
NOT_INSTALLED = 3


def guard(path):
    """Reject redirection rather than traversing a user-controlled link."""
    path = Path(path).absolute()
    for item in (path, *path.parents):
        if item.is_symlink() or (
            item.exists()
            and getattr(item.lstat(), "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024)
        ):
            raise ValueError("Preserve redirected path: " + str(item))
    return path


def settings_path(home):
    return guard(Path(home) / ".claude" / "settings.json")


def read_settings(home):
    """Return the parsed Claude Code settings, or None when the file is absent."""
    path = settings_path(home)
    if not path.exists():
        return None
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(
            "Claude Code settings are not valid JSON; fix or preserve " + str(path)
        ) from error
    if not isinstance(settings, dict):
        raise ValueError("Claude Code settings must be a JSON object: " + str(path))  # noqa: TRY004 - invalid file content; callers catch ValueError
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict) or not isinstance(hooks.get(HOOK_EVENT, []), list):
        raise ValueError("Unexpected hooks layout; preserve " + str(path))  # noqa: TRY004 - invalid file content; callers catch ValueError
    for group in hooks.get(HOOK_EVENT, []):
        if not isinstance(group, dict) or not isinstance(group.get("hooks", []), list):
            raise ValueError("Unexpected hooks layout; preserve " + str(path))  # noqa: TRY004 - invalid file content; callers catch ValueError
    return settings


def commands(settings):
    return [
        hook.get("command")
        for group in (settings or {}).get("hooks", {}).get(HOOK_EVENT, [])
        for hook in group.get("hooks", [])
        if isinstance(hook, dict)
    ]


def is_installed(settings):
    return HOOK_COMMAND in commands(settings)


def without(settings, removable):
    """Remove matching hooks only; drop containers that this removal left empty."""
    result = json.loads(json.dumps(settings))
    hooks = result.get("hooks")
    if not isinstance(hooks, dict) or HOOK_EVENT not in hooks:
        return result
    groups = []
    for group in hooks[HOOK_EVENT]:
        kept = [
            hook
            for hook in group.get("hooks", [])
            if not (isinstance(hook, dict) and hook.get("command") in removable)
        ]
        if len(kept) == len(group.get("hooks", [])):
            groups.append(group)
        elif kept:
            groups.append(dict(group, hooks=kept))
    if groups or not hooks[HOOK_EVENT]:
        hooks[HOOK_EVENT] = groups
        return result
    del hooks[HOOK_EVENT]
    if not hooks:
        del result["hooks"]
    return result


def write_settings(home, original, updated):
    if updated == original:
        return False
    path = settings_path(home)
    guard(path.parent).mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        stage = Path(staged.name)
        staged.write((json.dumps(updated, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    try:
        os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)
    return True


def install(home):
    settings = read_settings(home)
    current = settings or {}
    legacy = [command for command in commands(current) if command in LEGACY_ASK_MATT_COMMANDS]
    updated = without(current, KNOWN_HOOK_COMMANDS | LEGACY_ASK_MATT_COMMANDS)
    updated.setdefault("hooks", {}).setdefault(HOOK_EVENT, []).append(
        {"hooks": [{"type": "command", "command": HOOK_COMMAND}]}
    )
    if is_installed(settings) and not legacy and commands(current).count(HOOK_COMMAND) == 1:
        print(NAME + " is already installed: " + str(settings_path(home)))
        return
    write_settings(home, settings, updated)
    for _ in legacy:
        print("Removed the duplicate ask-matt reminder hook from " + str(settings_path(home)))
    print(NAME + " installed: " + str(settings_path(home)))


def uninstall(home):
    settings = read_settings(home)
    if settings is not None and write_settings(
        home, settings, without(settings, KNOWN_HOOK_COMMANDS)
    ):
        print(NAME + " removed: " + str(settings_path(home)))
    else:
        print(NAME + " was not installed.")


def hint():
    print(
        "Optional: " + NAME + " is not installed. It reminds Claude Code to use "
        "ask-matt for engineering requests and to ask which skill to use at each new "
        "discussion. Install it later from the skills repository with: "
        "python discussion-picker-hook/scripts/install.py install"
    )


def interactive():
    """A person can see and answer the question only when both ends are terminals."""
    return sys.stdin.isatty() and sys.stdout.isatty()


def offer(home, non_interactive):
    if is_installed(read_settings(home)):
        # Report the check so a finished installation shows it was done.
        print(NAME + " is already installed: " + str(settings_path(home)))
        return
    if non_interactive or not interactive():
        hint()
        return
    answer = input(
        "Install " + NAME + " (Claude Code reminder: ask-matt for engineering requests, "
        "and ask working-backwards / ask-matt / doc-coauthoring at each new discussion)? "
        "[y/N] "
    )
    if answer.strip().casefold() in {"y", "yes"}:
        install(home)
    else:
        print(NAME + " was not installed. " + "Run this installer later to add it.")


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument(
        "operation",
        nargs="?",
        choices=["install", "uninstall", "status", "offer"],
        default="install",
    )
    result.add_argument("--home", type=Path, default=Path.home())
    result.add_argument(
        "--non-interactive",
        action="store_true",
        help="With offer: never ask; print how to install instead.",
    )
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        home = guard(args.home)
        if args.operation == "install":
            install(home)
        elif args.operation == "uninstall":
            uninstall(home)
        elif args.operation == "status":
            installed = is_installed(read_settings(home))
            print(NAME + (" is installed." if installed else " is not installed."))
            return 0 if installed else NOT_INSTALLED
        else:
            offer(home, args.non_interactive)
        return 0
    except (OSError, ValueError, EOFError) as error:
        print(NAME + " stopped: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
