# Skills monorepo

- `governed-engineering-skills/` owns the existing engineering package, canonical promoted Skill sources, installers, assembly, version metadata and tests. Read its `AGENTS.md` and `CLAUDE.md` before changing it.
- `doc-coauthoring/` owns the standalone dual-platform documentation package when present.
- `working-backwards/` owns the standalone Claude Code Working Backwards discussion package (skill, installer, release flow without marketplace).
- `discussion-picker-hook/` owns the single Claude Code `UserPromptSubmit` reminder hook; the working-backwards, doc-coauthoring and governed-engineering-skills installers offer it from the same content and never write their own hook.
- Root `.github/`, `release-packages.json`, marketplace catalogs, architecture, .github/validation and canonical specifications coordinate packages. Do not create nested Git repositories or duplicate editable Skill trees.
- Each package has its own changesets, changelog, Version PR branch, immutable version tags and generated consumer branch. A version operation stages only its declared package root.
- Engineering installers, assembly and validation entrypoints live only inside `governed-engineering-skills/`; legacy root aliases have been removed.
- Preserve existing user work and untracked data. Stage explicit reviewed paths; do not use repository-wide `git add -A`. Generated consumer branches are never editable source.

Cross-package tests: `python -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py" -v`. Engineering assembly: `python governed-engineering-skills/scripts/assemble_plugin.py rehearse`.

Repository validation settings are authored under `.github/validation/`. Run `python .github/scripts/prepare_validation.py` before architecture/layout commands. Root `validation/`, `spec-governance/` and `artifacts/` are ignored local state; never stage their execution output.
