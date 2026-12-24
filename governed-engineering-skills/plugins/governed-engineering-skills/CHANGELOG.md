# Governed Engineering Skills

## 0.30.0

### Added

- tdd asks once, before any code is written, which existing features the change checks (all, key features or by dependency). One table shows which features have a test, which will get one and which cannot be tested, and the answer goes into the change's SPEC.
- A feature counts as tested only when a test uses it from its entry point the way the user does; missing tests are added before the code changes, and a feature tested only with fakes is marked as not tested on real hardware.
- Every feature a change adds or edits writes a readable log through one log module, with the levels Info, Warning and Error, and sends events when the product already has them. A log module the project already has keeps its output, levels and line format; a project that only calls printf or print gets one that writes to the same place. The SPEC lists every log line and the tests compare the whole line.
- delivery-quality-gate makes one HTML test report from the record the tests write, with the replies, events and log lines as evidence. The shared program make_test_report.py decides pass or fail and refuses incomplete data. It needs Python 3.11 or newer.
- A behaviour a change deliberately alters is listed in the SPEC, and its old test's expected value changes before the code.

### Changed

- delivery-quality-gate requires every test in the chosen scope to pass instead of always the whole suite, and a delivery with an open real-device acceptance row is reported as not complete yet.
- The delivery report lists the tests not run, the features not checked, the features that could not be tested and the existing tests whose expected values changed.
- validate-on-device judges the project's own events or log first and keeps VAL_ lines for statistics and high-rate measurements.
- code-review checks log lines and events, and ask-matt presents the log lines, new test positions and small decisions at the top of the SPEC.

## 0.29.2

### Fixed

- The Windows Marketplace installer no longer wraps its error message, so PowerShell's error formatting cannot split the Claude Code setup link.

## 0.29.1

### Changed

- Every Python script, tool and test passes the repository's ruff and mypy checks; behaviour is unchanged.

## 0.29.0

### Added

- optimizing-performance skill: module performance goals from CLAUDE.md, C/C++ firmware and Python checklists, before and after numbers for every optimization, regression thresholds by goal type, and baseline files in Git.
- ask-matt routes optimization requests to optimizing-performance, and performance regressions to optimizing-performance with diagnosing-bugs.
- New projects agree a performance goal for each module before implementation starts (grill-me, grill-with-docs, ask-matt).

### Changed

- The ask-matt row for diagnosing-bugs now covers broken, failing or flaky behaviour; slowness has its own row.

## 0.28.0

### Breaking Changes

- Removed 19 shipped skills: engineering-risk-routing, implement, implement-spec, formatter-governance, verification-ladder, to-spec, to-tickets, wayfinder, triage, setup-matt-pocock-skills, codebase-design, improve-codebase-architecture, resolving-merge-conflicts, handoff, wait-what, wizard, to-questionnaire, teach and writing-for-agents; their docs pages stay as archived pages.
- spec-governance no longer ships spec_contract.py or the managed delivery scripts; SPECs follow three rules, a template and scripts/check_spec.py.
- validate-on-device replaces its profile, guided-session and evidence-bundle tooling with one small runner and a simple scenario profile.

### Added

- ask-matt skill table: the matching skill is loaded before acting and named on the first reply line.
- spec-governance SPEC template and structure check script; acceptance rows name the verification layer 開發機 or 實機.
- pr writes Gerrit commit messages with summary, before/after evidence and how easy the change is to undo.

### Changed

- After 開始執行, ask-matt runs tdd, delivery-quality-gate, validate-on-device for 實機 rows, code-review and pr in order; tdd applies to every code change, firmware included, through a fake hardware abstraction.
- delivery-quality-gate keeps the project's formatter and formats only changed code.
- explain-code-flow explains any project from source evidence without architecture files.
- diagnosing-bugs may add listed, uncommitted, temporary debug logs before 開始執行.

### Fixed

- tdd, delivery-quality-gate and code-review were never loaded because only the user-invoked implement skill called them; ask-matt now calls them directly.

## 0.27.1

### Fixed

- Every release now also advances the Claude Code plugin version in .claude-plugin/plugin.json by the same bump, so installed mattpocock-skills plugins receive released skills through claude plugin update.

## 0.27.0

### Added

- The delivery-quality-gate skill runs functional tests, Lint and Typecheck before any code-changing delivery is reported complete, records missing check commands in the project, and ends with a four-row report of functional tests, Lint, Typecheck and format.

### Changed

- implement, implement-spec and ask-matt call delivery-quality-gate before reporting code-changing work complete.

## 0.26.0

### Added

- The Windows and Linux installers install a missing Claude Code CLI with Anthropic's official native installer, then install the Plugin in the same run.

### Changed

- The installer target menu reads "Claude Code + CLI", and an already installed discussion-picker-hook is reported after a Claude Code install instead of being checked silently.
- Skills synced with upstream mattpocock/skills 0cf239c: code-review reviews uncommitted and untracked changes, implement reviews all session commits when a commit is authorized, implement-spec delegates hands-on work to fresh subagents, and grilling looks up every fact itself while keeping one persisted decision at a time.

### Fixed

- The Linux desktop entry loads in desktop environments that follow the Desktop Entry escaping rules, not only in Thunar; it now needs python3.

## 0.25.1

### Fixed

- Windows project validation no longer reports an unchanged SPEC as changed while opening, and aliased (8.3 short name) project roots are accepted.

## 0.25.0

### Added

- After the Claude Code plugin install, the launchers offer discussion-picker-hook from the same checkout; non-interactive runs only print a hint.

## 0.24.0

### Added

- Windows and Linux launchers install for Codex, Claude Code, or both, with an interactive choice, -Target/--target selection, and Codex as the non-interactive default.
- Claude Code installation adds or updates the mattpocock Marketplace from ShinWeiPeng/skills and installs mattpocock-skills at user scope, pointing to the Claude Code setup guide when the claude CLI is missing.
- Question policy accepts Claude Code AskUserQuestion as a structured menu under the unchanged Plan-only menu rule.

### Changed

- Skills hand off with neutral skill names instead of Codex-only $skill-name calls and describe the agent rather than Codex as the actor.
- Architecture governance rejects Claude as an AI approver; the Claude plugin manifest points to ShinWeiPeng/skills and moves to 1.4.0.

## 0.23.3

### Fixed

- Read growing canonical SPECs in chunks without a fixed total size cap, retain full history hashes and reject malformed or changing input.
- Use a consistent decimal 5 MB limit for finite validation documents and actionable size diagnostics without changing capture or patch quotas.

## 0.23.2

### Changed

- Relocate authoritative engineering sources beneath a package root while preserving plugin and Marketplace identities.

### Fixed

- Resolve tracked sources from the Git root and release independently from sibling packages.

## 0.23.1

### Fixed

- Require registered diagnosis fixes to carry current six-dimension SPEC comparisons before managed edits; preserve pending questions across factual follow-ups.
- Bind comparisons to the exact proposal, task and contract while retaining valid covered-fix authority.

## 0.23.0

### Changed

- Separate document authoring from product execution authorization.
- Retire lifecycle hooks while preserving explicit discussion ownership and legacy history.
- Require executed public production-module SIL reports for host functional acceptance, with module-owned source hashes and separate verification results.

## 0.22.0

### Added

- Promoted whole-spec implementation, PR, retrospective, wizard and productivity skills.

### Changed

- Restore the 0.20.0-based implementation while preserving the published 0.21.0 release baseline for the automatic 0.22.0 minor release.
- Updated upstream workflows while retaining 0.20.0 canonical-spec and execution governance.
- Prefer GLOSSARY.md while preserving legacy CONTEXT.md discovery.

### Fixed

- Upstream wizard, tracker, review and forced-mutation verification fixes.

## 0.21.0

### Added

- Shared coding standards and structured implementation design validation.

### Changed

- Separated architecture workflows, formats and ADR governance; retained pending consolidated governance planning changes.

### Fixed

- Consistent SPEC acceptance parsing and bounded authorized preparation/file operations.

## 0.20.0

### Changed

- Consolidate shared specification, authorization, and repair workflows while preserving explicit confirmation and revision-bound authority.
- Limit layout governance to file placement, ownership, provenance, and references.

### Fixed

- Report incomplete acceptance selections before specification confirmation and distinguish generated definitions, valid plans, and verified evidence.
- Protect shared specification saves with bounded locking, verified merge baselines, and preserved concurrent discussion history.

## 0.19.0

### Added

- Version and governance compatibility inventory with validated cache reuse and explicit diagnosis.

### Fixed

- Restore legacy authorization only from provable original hashes and discussion history; retain bounded preparation and all admission checks.

## 0.18.0

### Added

- Bounded acceptance and validation preparation under retained execution authorization.

### Fixed

- Keep discussion in one canonical SPEC and automatically confirm complete adopted contracts after sourced review.
- Preserve execution authority across verified discussion-only history appends while rejecting changed contracts, broken history and revoked authority.

## 0.17.0

### Added

- Engineering discussion entry and trusted lifecycle hooks with bounded repair.

### Changed

- Keep read-only discussions and unadopted candidates outside formal SPEC materialization.

## 0.16.0

### Breaking Changes

- Require layout schema 1 and explicit immutable run references; migrate legacy test and evidence locations.

### Added

- Whole-project test ownership/dependency checks and exclusive run allocation with integrity validation.

## 0.15.0

### Added

- Project-bound validation plans and evidence checks across governed routing, delivery, and specification acceptance.

### Fixed

- Preserve project hardware verification obligations on short continuation and skill reload requests; reject missing, stale, or insufficient acceptance evidence.

## 0.14.0

### Changed

- Require visible current SPEC presentation and explicit scope-bound execution across projects.

### Fixed

- Reject hidden or missing SPEC reply evidence and audit unreported direct product writes.
- Allow ordinary nested governance source folders while preserving project control paths.

## 0.13.0

### Added

- Add mode-aware question preflight, open question persistence and versioned presentation recovery.

### Fixed

- Reject Default menu calls and incomplete final question replies in governed workflow evidence.

## 0.12.0

### Added

- Project-scoped managed delivery receipts, checked file replacement and observed trace auditing.

### Fixed

- Routing success no longer implies write authority; all-project discussion rules retain SPEC maintenance during implementation pauses.
- Execution-mode decisions use numbered replies; every SPEC revision revokes earlier execution authorization.
- Mixed discussion answers reconcile all decisions and require evidenced continuation before ending the turn.

## 0.11.0

### Added

- Versioned pending-question persistence and governed delivery admission CLI.

### Fixed

- Short answers and unanswered choices retain specification context without timeout-based continuation or unnecessary mode changes.
- Numeric working specification identifiers are no longer mistaken for telephone numbers during redaction.

## 0.10.1

### Fixed

- Made Plugin release fingerprints independent of local workspace artifacts.
- Made baseline-expiry governance tests deterministic over time.
- Added a tracked-file-only release rehearsal before publication eligibility.

## 0.10.0

### Added

- Centralized formatter governance for greenfield defaults, repository-style preservation, safe scaffold preflight, and pre-product checks.
- Added canonical-SPEC confirmation, clean-target protection, governed CLI fallback, and authorized installation evidence for full program-source formatting.
- Added project-governed Module Contract, SIL, Adapter Contract, PIL, HIL, and System/Soak planning with fail-closed evidence authority.

## 0.9.0

### Changed

- Explain the higher-level purpose of every active validate-on-device action before showing the current action, completion signal, and timeout.

## 0.8.2

### Fixed

- Prevent source checkouts from shadowing the governed Git Marketplace and validate same-name Marketplace sources before upgrade.

## 0.8.1

### Fixed

- Allow successful Codex stderr diagnostics on Windows PowerShell 5.1 without aborting Marketplace installation.

## 0.8.0

### Added

- Added native Windows and Linux Marketplace installers with bounded dependency provisioning.

### Changed

- Changed the user installation identity to the governed-engineering Marketplace.

## Unreleased

### Added

- Added native Windows and Linux Marketplace installers with prerequisite bootstrap, mode-aware Codex authentication, and non-destructive Plugin updates.

### Changed

- Renamed the generated Marketplace from `personal` to `governed-engineering` to avoid collisions with unrelated personal catalogs.

## 0.7.4

### Fixed

- Validate Python 3.11 or newer before the Windows one-click installer mutates the assembled Plugin.
- Fall back from an outdated PATH Python to the Windows Python Launcher's compatible Python 3 runtime and use the selected absolute interpreter throughout installation.
- Recover inherited Windows access only for the exact ignored Plugin artifact, with a bounded UAC fallback, and prevent sandbox-only ACLs from reaching future assembled artifacts.

## 0.7.3

### Fixed

- Fixed automatic Python discovery when the Windows one-click installer is launched without explicit command arguments.
- Verify a PATH-discovered Codex CLI before use and fall back to the executable Codex Desktop runtime when the PATH candidate is unavailable or inaccessible.

## 0.7.2

### Added

- Deterministic single-source Plugin assembly from the promoted engineering and productivity buckets
- A one-click local installer for Codex Desktop and CLI
- An optional generated Git Marketplace publication for Codex

### Changed

- Promoted engineering and productivity buckets now own all Plugin Skills
- Formal architecture governance now lives at the repository root
- Local installation adds a cache-only Codex version suffix without changing the formal release version

### Fixed

- Restored local Marketplace registration and Plugin reinstall from one launcher
- Bound assembled Plugin release-state fingerprints to the final generated artifact
- Removed unsupported ChatGPT web installation and release-evidence gates
- Made generated Marketplace publication tolerate an already-empty orphan worktree

## 0.7.1

### Fixed

- Fixed Windows installer detection for Codex CLI executables provided through PATH or nested Codex Desktop runtimes.

## 0.7.0

### Changed

- Moved working specifications to flat project-root pairs with structured discussion context and fail-closed legacy migration.

## 0.6.0

### Changed

- Persist governed grilling state, separate specification lifecycle writes from product execution authorization, and keep the installed policy independent of user-global AGENTS.md files.

## 0.5.1

### Fixed

- Reroute repository design decisions from read-only skills to grilling at the turn boundary and reconcile each answer before resuming.

## 0.5.0

### Added

- Added risk-triggered Debug Model Packets with visibly marked error paths, first-divergence evidence, and a user-confirmed computation-model gate before root-cause hypotheses or repair comparisons.

### Changed

- Replaced staged prerelease promotion with continuous stable-only SemVer while preserving plugin-only Version pull requests and immutable tags.

## 0.5.0-beta.6

### Changed

- Added backward-compatible schema 2.2.0 localized module summaries and function-first Architecture Description Views.

## 0.5.0-beta.5

### Changed

- Required two or three meaningful options for governed engineering decisions with a numbered-text fallback when structured choices are unavailable.

## 0.5.0-beta.4

### Added

- Added evidence-calibrated Flow cost, real-time, stack-assurance, and evolution governance.

### Changed

- Architecture improvement proposals now distinguish estimated, calibrated, validated, and blocked performance evidence.

## 0.5.0-beta.3

### Changed

- Make the governed plugin the repository's only active release unit.
- Create or update plugin-only Version pull requests from plugin-release/main.

### Fixed

- Remove recurring root Changesets failures from valid plugin pull requests.
- Skip existing plugin tags on non-release pushes without moving them.

## 0.5.0-beta.2

### Added

- Added the resume_confirmed_spec Python and CLI routing option with fail-closed validation.

### Fixed

- Required explicit confirmed-spec resume evidence so docs-only new work cannot bypass grill-with-docs.

## 0.5.0-beta.1

### Added

- Add repository-canonical change-set specifications and deterministic cross-task resolution.
- Add requirement-to-acceptance traceability and verified implementation evidence.

### Changed

- Require spec reconciliation, authorization, materialization, and verification before modifying workflows.
- Route confirmed specifications across tasks without repeating resolved grilling.

## 0.4.0-beta.1

### Added

- Add GuidedRouteDecision, ProjectStateAssessment, IntentAssessment, and repository-evidence contracts.

### Changed

- Make ask-matt the automatic entry for every software-engineering request.
- Add evidence-backed dual-axis ProjectState and ordered intent routing.
- Require one grilling interview before every repository-modifying change set.

## 0.3.0-beta.3

### Fixed

- Make release base-branch preparation idempotent and restrict automated Version PR updates to pull requests that are still open.

## 0.3.0-beta.2

### Fixed

- Allow the official Linux libclang archive to contain safe internal links without creating filesystem links or weakening traversal protection.
- Allow cumulative changesets in one prerelease group to retain their original SemVer bumps while validating the latest promotion independently.

## 0.3.0-beta.1

### Added

- Add a lock-pinned official Espressif Xtensa libclang provider with explicit install/verify commands and offline AST gate enforcement.

### Changed

- Require an explicit release intent to start a new major or minor prerelease group from an existing prerelease.
- Use clang 20.1.5 Python bindings and official esp-clang-libs 20.1.1_20250829 artifacts on Windows x64 and Linux amd64.

### Fixed

- Reject path-traversal and link entries when extracting libclang provider archives.

## 0.2.0-beta.2

### Fixed

- Require deterministic reading-level routing and complete Level 1 Flow guidance for code-understanding requests.

## 0.2.0-beta.1

### Breaking Changes

- Replaced the legacy public architecture commands with the single `architecture_cli.py` governance entrypoint.
- Upgraded the unpublished architecture contract to Schema 2.1.0 and rejected legacy RTOS-specific scheduling fields.

### Added

- Added workload-driven hard/soft real-time scheduling studies with RMA/RTA analysis and generated Markdown reports.
- Added Python AST coverage, composition-root validation, adoption readiness reports, release-zero baseline enforcement, and host/target assurance separation.
- Added an isolated SemVer lifecycle with alpha, beta, RC, stable, changelog, fingerprint, approval, and evidence gates.

### Changed

- Known legacy governance debt is remediated by default; only explicit non-AI temporary deferrals are allowed during development.
- Plugin release metadata now distinguishes compatibility version numbers from prerelease maturity and local Codex cachebusters.

### Fixed

- An empty legacy baseline no longer implies that architecture adoption, catalogs, composition, or analyzer evidence is complete.

## 0.1.0

### Added

- Initial local integration of engineering workflow, architecture governance, code-flow guidance, and runtime-evidence skills.
