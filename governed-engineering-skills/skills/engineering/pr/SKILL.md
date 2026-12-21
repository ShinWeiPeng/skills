---
name: pr
description: "Use when writing a commit message for Gerrit review: a short subject, a summary, before/after evidence, and whether the change is easy to undo. Model-invoked by ask-matt at the end of a delivery."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

The reviewer reads the commit message in Gerrit, so the message carries everything a PR body would. Use this template:

```text
<area>: <what changed, imperative, at most 72 characters>

Summary:
<two to five lines: what changed and why, in the project's GLOSSARY.md terms>

Evidence:
- Before: <failing test, wrong output, or measurement>
- After: <passing test, correct output, or measurement>
- Device: <validate-on-device verdict, or "not needed: no 實機 rows">

Undo: <easy | hard> - <one line: why, and what is affected if it goes wrong>

SPEC: specs/SPEC-####-<slug>.md
```

## Sections

Skip preambles and keep prose brief. Wrap body lines at 72 characters. Keep any trailer lines the project already uses (for example Gerrit's `Change-Id:`) at the very end, after the SPEC line.

### Summary

Say what changed and why, not how the diff is laid out. When a tiny call tree or file tree explains the change faster than prose, include it as indented text, kept to the few lines the reviewer needs.

### Evidence

Concrete proof that the change works, with a before and after. Test results and console output are the best evidence a commit message can carry: name the exact test that failed before and passes now. For acceptance rows marked `實機`, quote the `validate-on-device` verdict.

### Undo

`easy` when reverting the commit restores the old behaviour with no side effects. `hard` when the change writes persistent data, changes a protocol or file format, alters flash layout, or anything else a revert cannot take back. Name what is affected if the change goes wrong.
