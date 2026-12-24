---
"working-backwards": patch
---

No script changes since 0.3.1: its scripts already pass the repository's ruff and mypy checks (SPEC-0085). Every pull request now runs those checks through `python .github/scripts/check_python.py`.
