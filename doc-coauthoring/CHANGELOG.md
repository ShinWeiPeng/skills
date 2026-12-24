# Changelog

## 0.4.2

### Breaking Changes


### Added


### Changed

- The package's Python scripts pass the repository's ruff and mypy checks; their behaviour is unchanged.

### Fixed


## 0.4.1

### Breaking Changes


### Added


### Changed


### Fixed

- Building the release package on Windows no longer fails with "Access is denied" when another program briefly holds a newly written file.

## 0.4.0

### Breaking Changes

- Python 3.11 or newer is now required. On an older Python (such as the Python 3.9 that comes with macOS developer tools, or Python 3.10 on Ubuntu 22.04) the installer stops with a message and a python.org download link, and changes nothing.

### Added


### Changed

- The shell launcher also finds `python3.14`, `python3.13`, `python3.12` or `python3.11` when `python3` is older.

### Fixed


## 0.3.2

### Breaking Changes


### Added


### Changed


### Fixed

- Installing, switching or rolling back on Windows no longer fails with "Access is denied" when another program briefly holds a newly written skill file.

## 0.3.1

### Breaking Changes


### Added


### Changed


### Fixed

- The Linux desktop entry opens the installer terminal after a clone or ZIP download, because its launcher files are now executable.
- Double-clicking the desktop entry in Thunar (XFCE) opens the installer instead of closing the terminal immediately.

## 0.3.0

### Breaking Changes


### Added

- HackMD output rules, style guide and note validator, applied only when the user says the document goes to HackMD.
- An existing-discussion mode that runs all three stages without adding facts, and reuse of answers handed over by working-backwards.
- After a Claude Code install, offer discussion-picker-hook from the same checkout or release archive.

### Changed

- Documents follow a supplied example document, otherwise plain Markdown.

### Fixed


## 0.2.1

### Breaking Changes


### Added


### Changed


### Fixed

- Reword reader-testing instructions that referred to "the platform web app web interface" so they describe a web chat interface and what readers would type into a chat assistant or search box.

## 0.2.0

### Breaking Changes


### Added

- Direct Windows and Linux skill installation with Codex/Claude target selection and retained versions.
- Version listing, switching, rollback, and unchanged-content reinstall.
- Linux desktop double-click entry with interactive target selection, visible result/exit code, and Enter-to-close.

### Changed

- Include direct installation entrypoints and package version metadata in published artifacts.

### Fixed

- Preserve existing user skill content on conflicts and recover prior activations after installation failures.

## 0.1.0

### Breaking Changes


### Added

- Adapt the pinned Anthropic three-stage coauthoring workflow for Codex and Claude.

### Changed


### Fixed


The initial 0.1.0 release is proposed through a Version PR.
