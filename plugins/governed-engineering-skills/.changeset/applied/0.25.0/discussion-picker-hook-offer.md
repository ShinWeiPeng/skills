---
"governed-engineering-skills": minor
---

After installing the Claude Code plugin, the Windows and Linux launchers check for discussion-picker-hook in the same checkout. When it is missing they ask whether to install it (Python 3 runs that step); `-NonInteractive` / `--non-interactive` runs only print a hint, and a missing hook installer or Python is reported without failing the plugin installation. Codex installs are unchanged.
