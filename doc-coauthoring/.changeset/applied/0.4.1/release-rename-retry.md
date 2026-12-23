---
"doc-coauthoring": patch
---

Retry the final rename of a generated release folder (`dist/doc-coauthoring-release` and `dist/doc-coauthoring`) for up to about 1.3 seconds when Windows refuses it with `PermissionError` (WinError 5) because another program, such as TortoiseGit's status cache, briefly holds a newly written file. A lock that does not clear still stops the build with the original error.
