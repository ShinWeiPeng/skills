#!/usr/bin/env python3
"""Count which skills Claude Code sessions actually loaded (SPEC-0079 success measure).

Usage:
    python scripts/skill_usage_report.py --since 2026-12-22 --exclude skill-skills
    python scripts/skill_usage_report.py --root ~/.claude/projects --json

A session counts as a code change when it edits or writes a file outside specs/.
SPEC-0079 is met when at least 80% of code-change sessions loaded tdd,
delivery-quality-gate and code-review, and debugging sessions loaded diagnosing-bugs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

DELIVERY_SKILLS = ("tdd", "delivery-quality-gate", "code-review")
TARGET = 0.8
DEBUG_WORDS = re.compile(r"\b(debug|diagnose|crash|hang|reset|broken|fails?|failing|bug)\b|當機|錯誤|異常|除錯|重置", re.IGNORECASE)
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def _session(path: Path, since: str) -> dict | None:
    skills: set[str] = set()
    code_change = False
    debug = False
    prompts = 0
    first = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        first = first or (event.get("timestamp") or "")[:10] or None
        content = (event.get("message") or {}).get("content")
        if event.get("type") == "user":
            texts = [content] if isinstance(content, str) else [
                b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text"
            ]
            for text in texts:
                # Only the user's own first prompts decide whether a session is about a bug;
                # injected reminders, command output and tool results do not.
                if prompts < 2 and text.strip() and not text.lstrip().startswith("<"):
                    prompts += 1
                    debug = debug or bool(DEBUG_WORDS.search(text))
        if isinstance(content, str):
            continue
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") != "tool_use":
                continue
            arguments = block.get("input") or {}
            if block.get("name") == "Skill":
                skills.add(str(arguments.get("skill", "")).split(":")[-1])
            elif block.get("name") in EDIT_TOOLS:
                target = str(arguments.get("file_path", "")).replace("\\", "/")
                if "/specs/" not in "/" + target:
                    code_change = True
    if first is None or first < since:
        return None
    return {"skills": skills, "code_change": code_change, "debug": debug}


def build_report(root: Path, since: str, exclude: list[str]) -> dict:
    sessions = []
    for path in sorted(Path(root).glob("*/*.jsonl")):
        if any(word in path.parent.name for word in exclude):
            continue
        session = _session(path, since)
        if session is not None:
            sessions.append(session)
    counts: Counter[str] = Counter()
    for session in sessions:
        counts.update(session["skills"])
    changes = [s for s in sessions if s["code_change"]]
    coverage = {
        skill: (round(sum(skill in s["skills"] for s in changes) / len(changes), 3) if changes else 0.0)
        for skill in DELIVERY_SKILLS
    }
    debugging = [s for s in sessions if s["debug"]]
    diagnosed = sum("diagnosing-bugs" in s["skills"] for s in debugging)
    return {
        "since": since,
        "sessions": len(sessions),
        "skill_sessions": dict(counts.most_common()),
        "code_change_sessions": len(changes),
        "delivery_coverage": coverage,
        "delivery_target_met": bool(changes) and all(v >= TARGET for v in coverage.values()),
        "debug_sessions": len(debugging),
        "debug_sessions_with_diagnosing_bugs": diagnosed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path.home() / ".claude" / "projects")
    parser.add_argument("--since", default="0000-00-00", help="first session date to include, YYYY-MM-DD")
    parser.add_argument("--exclude", action="append", default=[], help="skip project folders containing this text")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result = build_report(args.root, args.since, args.exclude)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"Sessions since {result['since']}: {result['sessions']}")
    print(f"Code-change sessions: {result['code_change_sessions']}")
    for skill, share in result["delivery_coverage"].items():
        print(f"  {skill}: {share:.0%} of code-change sessions (target {TARGET:.0%})")
    print(f"Debugging sessions: {result['debug_sessions']}, with diagnosing-bugs: {result['debug_sessions_with_diagnosing_bugs']}")
    print("Target met" if result["delivery_target_met"] else "Target not met")
    print("Skill loads (sessions):")
    for skill, count in result["skill_sessions"].items():
        print(f"  {skill}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
