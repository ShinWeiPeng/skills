---
"working-backwards": minor
---

Require Python 3.11 or newer, matching the Python version the repository's lint, type checks and CI use. The shell and Windows launchers and `scripts/install.py` itself now stop with a clear message and a python.org link on an older Python, before they change anything. The shell launcher also tries `python3.14` down to `python3.11` when `python3` and `python` are older, so an existing newer Python is found without changing the system default. The bundled discussion-picker-hook installer checks the version the same way.
