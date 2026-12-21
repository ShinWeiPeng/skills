---
"governed-engineering-skills": patch
---

Every release now also advances the Claude Code plugin version in `.claude-plugin/plugin.json` by the same bump, on its own version line. Claude Code only offers an update when that version changes, so released skills (such as `delivery-quality-gate`) now reach installed `mattpocock-skills` plugins through `claude plugin update`.
