# Changelog

## 0.4.0

### Breaking Changes


### Added

- When ask-matt or another skill asks something the user cannot choose or understand, or the user asks for working-backwards by name, only that question is asked another way; the AI derives the answer with its reason, and the other skill continues once the user agrees.
- For a user who does not know the field, only questions they can answer are asked; the AI makes the professional choices and shows them in one table to confirm before the handoff, except those that cost money, are risky or are hard to change later, which are asked on the spot.
- A new step 2 breaks the whole conversation into problems; the user confirms what is in the list and the AI decides the order and says why, while a single problem is stated with the customer question in the same reply.
- A problem raised mid-discussion joins the list with its own SPEC and a one-line notice when it is related to the listed problems; an unrelated one starts a new topic while the current SPEC stays working, and the user is asked when it is unclear.

### Changed

- Working Backwards only changes how questions are asked; its SPEC rules are the same as ask-matt, one SPEC per change or decision, and each problem has its own SPEC that names its sibling SPECs and the ones it depends on.
- Problems of one product or system share the customer, headline and pain, which are asked once.
- With several problems, one ordered overall plan is shown and the handoff is asked once; only the SPECs that need not wait are handed off, and the others stay working and are listed with how to resume them.
- The handoff has exactly four options, a SPEC handed to ask-matt is confirmed first, a paused SPEC stays working, and a conclusion that needs no handoff is confirmed as soon as its problem is finished.

### Fixed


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


