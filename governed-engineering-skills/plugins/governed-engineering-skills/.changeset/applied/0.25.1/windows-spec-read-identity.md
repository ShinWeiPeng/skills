---
"governed-engineering-skills": patch
---

On Windows, project validation no longer reports an unchanged SPEC as "changed while opening": the file identity check skips `st_ctime`, which Python 3.12+ reports as a lazily updated metadata change time there (other platforms still compare it). Run storage and project validation also accept a project root spelled as a Windows 8.3 short name or another alias, while paths outside the project are still rejected.
