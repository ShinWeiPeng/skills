---
"governed-engineering-skills": patch
---

The Windows Marketplace installer prints its error message with `[Console]::Error.WriteLine` instead of `Write-Error` (SPEC-0084). Windows PowerShell 5.1 hard-wrapped `Write-Error` output to the console width and added the script path and `CategoryInfo` lines, so the Claude Code setup link could be split across two lines and could not be opened. The message is no longer wrapped; the exit code is still 1.
