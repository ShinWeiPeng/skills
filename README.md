# Skills

Clone this repository once to obtain the skill sources below. The engineering and document-coauthoring packages have independent release versions:

```text
skills/
├── governed-engineering-skills/  # Engineering workflows and existing history
├── doc-coauthoring/              # Document coauthoring for Codex and Claude
├── working-backwards/            # Working Backwards discussions for Claude Code
└── discussion-picker-hook/       # Claude Code prompt hook offered by the installers
```

```sh
git clone https://github.com/ShinWeiPeng/skills.git
```

| Package | Purpose | Version PR branch | Published consumer branch |
| --- | --- | --- | --- |
| [governed-engineering-skills](governed-engineering-skills/README.md) | Governed engineering workflows | `plugin-release/main` | `marketplace-release` |
| [doc-coauthoring](doc-coauthoring/README.md) | Context gathering, refinement and independent reader testing | `plugin-release/doc-coauthoring` | `doc-coauthoring-release` |
| [working-backwards](working-backwards/README.md) | Press release, FAQ and backwards plan, one SPEC per problem; direct Claude Code install, not in the marketplace | `plugin-release/working-backwards` | `working-backwards-release` |

Changes to one package go through its own feature PR, changeset, Version PR, changelog and `<package>@<version>` tag. Both packages may appear in a feature PR; each version change is reviewed independently. Automation publishes only after the respective Version PR is merged. Root navigation documents do not bump either package; shared release or CI changes validate both. See [release-packages.json](release-packages.json) for exact package boundaries.

Engineering installation and development commands live in `governed-engineering-skills/`. Open that folder to use its Windows `.cmd`, Linux `.sh` or Linux `.desktop` installer; assembly and validation use its `scripts/` directory. The legacy root launchers and root `scripts/` aliases have been removed. For installation, assembly and distribution-validation examples in engineering package documentation, including older references to “repository root”, use `governed-engineering-skills/` as the working directory. Plugin version-metadata commands use its `plugins/governed-engineering-skills/` directory. The `governed-engineering` marketplace and consumer branch are unchanged. Shared architecture and specifications remain at the Git root; CI definitions live under `.github/validation/`.

The root Claude marketplace retains its legacy name `mattpocock` and catalogs both packages. Dedicated generated consumer branches each contain only their own package. Follow each package README for installation and validation status. Package manifests and release-state files record their independently reviewed versions.

Each package has its own license/provenance records. The doc workflow derives from the pinned Anthropic example; review [its upstream attribution and license basis](doc-coauthoring/UPSTREAM.md). General document writing uses the doc workflow; engineering changes continue to enter through the engineering router.

## discussion-picker-hook

[discussion-picker-hook](discussion-picker-hook/README.md) writes one Claude Code `UserPromptSubmit` hook: engineering requests go to `ask-matt` first, and each new discussion starts by asking for working-backwards, ask-matt or doc-coauthoring. The working-backwards, doc-coauthoring and governed-engineering-skills installers offer it from the same checkout or release archive after installing; it is not separately released. HackMD notes are written with doc-coauthoring.

## Repository maintenance files

`.github/workflows/` and `.github/scripts/` maintain reviewed releases. Version jobs push and open Version PRs as a GitHub App; [.github/RELEASE-APP.md](.github/RELEASE-APP.md) lists its one-time setup. `.github/tests/` holds the cross-package release contracts; `.github/validation/` holds their authored validation definitions and platform cases. The root `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json` are the Codex and Claude catalogs, not private session state.

Before running repository architecture/layout commands in a fresh checkout:

```sh
python .github/scripts/prepare_validation.py
python -m unittest discover -s .github/tests/flows/plugin-integration/monorepo -p "test_*.py" -v
```

The preparation command creates ignored `validation/` compatibility copies for existing governance tools. It updates only unchanged generated files or adopts byte-identical existing settings; it refuses to overwrite a human edit. Edit `.github/validation/`, then rerun preparation.

Execution state stays in local `spec-governance/`, test and validation reports stay in local `artifacts/`, and generated acceptance projections/copies stay in local `validation/`. These directories are ignored and excluded from new commits; existing local files are retained. Necessary skill sources, release metadata, CI tests/settings, and reviewed specifications remain tracked. Existing published tags and historical Git commits remain unchanged.

## Python lint and typecheck

Every tracked Python file passes ruff and mypy with the settings in the root `pyproject.toml` (line length 100, checked against Python 3.11, default rules). The `Python lint` workflow runs the same check on every pull request and fails on any problem. To run it locally:

```sh
python -m pip install -r .github/requirements-lint.txt
python .github/scripts/check_python.py
```

The check runs ruff on each top-level folder and mypy on each folder separately, and keeps tool caches outside the repository. Fix a reported problem instead of disabling its rule; when a line truly cannot be fixed, add `# noqa: <rule>` or `# type: ignore[<code>]` with the reason on the same line (the three `UP036` version checks in the `install.py` scripts keep theirs on the line above).
