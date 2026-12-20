---
"governed-engineering-skills": minor
---

Sync the skills with upstream `mattpocock/skills` at `0cf239c` while keeping the fork's governed workflow. `code-review` now reviews uncommitted and untracked changes since the merge-base, and starts every sub-agent with a fresh context window. `implement` fetches a ticket's spec with the ticket and, when a commit is authorized, reviews all commits made in the session; without commit authorization it reviews the uncommitted working tree. `implement-spec` delegates all hands-on work to fresh subagents and rewrites the PR body and comments the review reports before marking the PR ready. `grilling` looks up every fact itself and finishes only when the frontier is empty, still one persisted decision at a time. Other upstream wording fixes land in `domain-modeling`, `improve-codebase-architecture`, `tdd`, `wayfinder`, `to-tickets`, `prototype`, `retro`, `research`, `teach`, `handoff`, `wizard` and `setup-matt-pocock-skills`.
