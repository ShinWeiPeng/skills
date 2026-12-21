---
name: grill-with-docs
description: Interview engineering work in a project that has docs (GLOSSARY.md, ADRs, SPECs) but no code yet, and keep the glossary and ADRs current as decisions land. Model-invoked by ask-matt; users need not name it.
---

Call the Skill tool twice, for "grilling" and "domain-modeling".

Read the existing `GLOSSARY.md`, ADRs and SPECs before the first question, and use their terms. When a decision introduces or sharpens a term, update `GLOSSARY.md`; when it is hard to reverse, offer an ADR. These documentation writes belong to the same SPEC and do not start a second interview.

The project has no code yet. When the whole project has been discussed, and before implementation starts, list its modules and agree a performance goal for each module with the user, one module at a time: on time, save CPU, save RAM, multi-core speedup, or none. Record the goals in the SPEC. Writing them into the `CLAUDE.md` goal table and its trigger line, as `optimizing-performance` describes, is the first step after 開始執行.
