---
"doc-coauthoring": patch
---

Clean `validate_hackmd_note.py`, the last script of the package with ruff findings, without changing what it does (SPEC-0085). Every pull request now runs ruff and mypy through `python .github/scripts/check_python.py`.
