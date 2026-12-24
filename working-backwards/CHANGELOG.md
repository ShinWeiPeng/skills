# Changelog

## 0.3.2

### Breaking Changes


### Added


### Changed

- No script changes since 0.3.1; every pull request now checks the package's Python scripts with ruff and mypy.

### Fixed


## 0.3.1

### Breaking Changes


### Added


### Changed


### Fixed

- Building the release package on Windows no longer fails with "Access is denied" when another program briefly holds a newly written file.

## 0.3.0

### Breaking Changes

- Python 3.11 or newer is now required. On an older Python (such as the Python 3.9 that comes with macOS developer tools, or Python 3.10 on Ubuntu 22.04) the installer stops with a message and a python.org download link, and changes nothing.

### Added


### Changed

- The shell launcher also finds `python3.14`, `python3.13`, `python3.12` or `python3.11` when `python3` is older.

### Fixed


## 0.2.3

### Breaking Changes


### Added


### Changed


### Fixed

- Installing, switching, rolling back or uninstalling on Windows no longer fails with "Access is denied" when another program briefly holds a newly written skill file.

## 0.2.2

### Breaking Changes


### Added


### Changed

- Discussions are recorded with the lighter spec-governance rules: Pending Question before asking, Discussion and Decisions after each answer, and status: confirmed to finish.

### Fixed


## 0.2.1

### Breaking Changes


### Added


### Changed


### Fixed

- The Linux desktop entry opens the installer terminal after a clone or ZIP download, because its launcher files are now executable.
- Double-clicking the desktop entry in Thunar (XFCE) opens the installer instead of closing the terminal immediately.

## 0.2.0

### Breaking Changes


### Added

- After installing, offer discussion-picker-hook from the same checkout or release archive; ask with a terminal and only print a hint without one.
- The closing handoff can pass the discussion to doc-coauthoring with the reader, purpose and success criteria already answered.

### Changed

- The installer no longer writes its own prompt hook and removes the 0.1.0 hook on install, switch, rollback and uninstall.
- A new discussion starts with a working-backwards / ask-matt / doc-coauthoring choice.

### Fixed


## 0.1.0

### Breaking Changes


### Added

- Working Backwards discussion skill (press release, FAQ, backwards plan) recorded in one spec-governance SPEC and handed to ask-matt for engineering work.
- Claude Code installer that adds and removes a UserPromptSubmit reminder hook without touching other settings.

### Changed


### Fixed


