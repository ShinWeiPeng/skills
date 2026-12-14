---
"working-backwards": minor
---

The installer no longer writes its own Claude Code prompt hook and removes the 0.1.0 hook on install, switch, rollback and uninstall. After installing it offers discussion-picker-hook from the same checkout or release archive: it asks when a terminal is available, only prints a hint otherwise, and its outcome never changes the Working Backwards installation. A new discussion now starts with a working-backwards / ask-matt / doc-coauthoring choice, and the closing handoff can also pass the discussion to doc-coauthoring with the reader, purpose and success criteria already answered.
