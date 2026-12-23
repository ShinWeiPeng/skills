---
"working-backwards": patch
---

Retry a folder or file rename for up to about 1.3 seconds when Windows refuses it with `PermissionError` (WinError 5) because another program, such as TortoiseGit's status cache, antivirus or a sync client, briefly holds a newly written file. Other errors still stop the installation at once, and a lock that does not clear still stops it with the original error and the previous installation unchanged.
