#!/bin/sh
set -eu

MARKETPLACE=governed-engineering
REPOSITORY=https://github.com/ShinWeiPeng/skills.git
REF=marketplace-release
PLUGIN=governed-engineering-skills
CODEX_VERSION=0.147.0
NON_INTERACTIVE=0
TARGET=
CODEX_WORKDIR=${TMPDIR:-/tmp}
CLAUDE_MARKETPLACE=mattpocock
CLAUDE_SOURCE=ShinWeiPeng/skills
CLAUDE_PLUGIN=mattpocock-skills
CLAUDE_INSTALL_DOCS=https://code.claude.com/docs/en/setup
CLAUDE_INSTALLER_URL=https://claude.ai/install.sh
CLAUDE_BIN=

log() { printf '%s\n' "$*"; }
fail() { log "ERROR: $*" >&2; exit 1; }
run_codex() { (CDPATH='' cd -- "$CODEX_WORKDIR" && codex "$@"); }
run_claude() { (CDPATH='' cd -- "$CODEX_WORKDIR" && "$CLAUDE_BIN" "$@"); }
# PATH first, then the official native installer's location, which a running
# shell may not have on PATH yet.
resolve_claude() {
  if command -v claude >/dev/null 2>&1; then command -v claude; return 0; fi
  if [ -n "${HOME:-}" ] && [ -x "$HOME/.local/bin/claude" ]; then
    printf '%s\n' "$HOME/.local/bin/claude"; return 0
  fi
  return 1
}
has_downloader() { command -v curl >/dev/null 2>&1 || command -v wget >/dev/null 2>&1; }
download_to() {
  if command -v curl >/dev/null 2>&1; then
    curl --fail --location --silent --show-error "$1" -o "$2"
  else
    wget -q -O "$2" "$1"
  fi
}
codex_version() {
  run_codex --version 2>/dev/null | sed -n 's/.*\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\).*/\1/p' | head -n 1
}
version_at_least() {
  awk -v actual="$1" -v required="$2" 'BEGIN {
    split(actual, a, "."); split(required, r, ".")
    for (i = 1; i <= 3; i++) {
      if ((a[i] + 0) > (r[i] + 0)) exit 0
      if ((a[i] + 0) < (r[i] + 0)) exit 1
    }
    exit 0
  }'
}
run_root() {
  if [ "$(id -u)" -eq 0 ]; then "$@"; return; fi
  [ "$NON_INTERACTIVE" -eq 0 ] || fail "--non-interactive requires existing root privilege for system packages."
  command -v sudo >/dev/null 2>&1 || fail "sudo is required to install system packages."
  sudo "$@"
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --non-interactive) NON_INTERACTIVE=1 ;;
    --target=*) TARGET=${1#--target=} ;;
    --target)
      [ "$#" -ge 2 ] || fail "--target requires codex, claude or both."
      shift
      TARGET=$1
      ;;
    *) fail "Unknown option: $1" ;;
  esac
  shift
done

if [ -z "$TARGET" ]; then
  if [ "$NON_INTERACTIVE" -eq 0 ] && [ -t 0 ]; then
    log "Install Governed Engineering Skills for:"
    log "  1) Codex Desktop and CLI"
    log "  2) Claude Code + CLI"
    log "  3) Both"
    while [ -z "$TARGET" ]; do
      printf 'Choose 1, 2 or 3 [1]: '
      IFS= read -r answer || answer=
      case "$answer" in
        ''|1) TARGET=codex ;;
        2) TARGET=claude ;;
        3) TARGET=both ;;
        *) log "Enter 1, 2 or 3." ;;
      esac
    done
  else
    TARGET=codex
  fi
fi
case "$TARGET" in
  codex) INSTALL_CODEX=1; INSTALL_CLAUDE=0 ;;
  claude) INSTALL_CODEX=0; INSTALL_CLAUDE=1 ;;
  both) INSTALL_CODEX=1; INSTALL_CLAUDE=1 ;;
  *) fail "Unknown target '$TARGET'. Use codex, claude or both." ;;
esac

[ -r /etc/os-release ] || fail "Unsupported Linux distribution: /etc/os-release is missing."
# shellcheck disable=SC1091
. /etc/os-release
case "${ID:-}" in
  ubuntu|debian)
    PROVIDER=apt
    INSTALL="apt-get install -y git"
    NODE_PACKAGES="nodejs npm"
    ;;
  fedora|rhel|centos|rocky|almalinux)
    PROVIDER=dnf
    INSTALL="dnf install -y git"
    NODE_PACKAGES="nodejs npm"
    ;;
  *) fail "Unsupported Linux distribution '${ID:-unknown}'. Supported: Ubuntu, Debian, Fedora, RHEL." ;;
esac

if [ "$INSTALL_CODEX" -eq 1 ]; then
  INSTALL="$INSTALL $NODE_PACKAGES"
fi
# The official Claude Code installer is fetched with curl or wget when 'claude' is missing.
NEEDS_CURL=0
if [ "$INSTALL_CLAUDE" -eq 1 ] && ! resolve_claude >/dev/null && ! has_downloader; then
  NEEDS_CURL=1
  INSTALL="$INSTALL curl"
fi
if ! command -v git >/dev/null 2>&1 || [ "$NEEDS_CURL" -eq 1 ] || {
  [ "$INSTALL_CODEX" -eq 1 ] && { ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; }
}; then
  log "Installing prerequisites with $PROVIDER."
  # The command is selected from the fixed provider contract above, never user input.
  # shellcheck disable=SC2086
  run_root $INSTALL
fi

# Each target runs in a subshell so one failure is reported without hiding the other.
fail_target() { log "ERROR: $*" >&2; exit 1; }

install_codex() (
  set -e
  CURRENT_CODEX_VERSION=
  if command -v codex >/dev/null 2>&1; then
    CURRENT_CODEX_VERSION=$(codex_version)
  fi
  if [ -z "$CURRENT_CODEX_VERSION" ] || ! version_at_least "$CURRENT_CODEX_VERSION" "$CODEX_VERSION"; then
    log "Installing Codex $CODEX_VERSION."
    run_root npm install --global "@openai/codex@$CODEX_VERSION"
  fi
  CURRENT_CODEX_VERSION=$(codex_version)
  [ -n "$CURRENT_CODEX_VERSION" ] || fail_target "Codex is installed but does not report a semantic version."
  version_at_least "$CURRENT_CODEX_VERSION" "$CODEX_VERSION" \
    || fail_target "Codex $CURRENT_CODEX_VERSION is older than required $CODEX_VERSION after installation."

  if ! run_codex login status >/dev/null 2>&1; then
    [ "$NON_INTERACTIVE" -eq 0 ] || fail_target "Codex authentication is required before a non-interactive install."
    run_codex login --device-auth || fail_target "Codex device authentication failed."
  fi

  MARKETPLACE_JSON=$(run_codex plugin marketplace list --json) \
    || fail_target "Codex Marketplace inventory could not be read."
  MARKETPLACE_STATE=$(printf '%s\n' "$MARKETPLACE_JSON" | node -e '
  const fs = require("fs");
  const marketplace = process.argv[1];
  const repository = process.argv[2];
  const payload = JSON.parse(fs.readFileSync(0, "utf8"));
  const matches = (payload.marketplaces || []).filter(item => item.name === marketplace);
  const exact = matches.filter(item => item.marketplaceSource &&
    item.marketplaceSource.sourceType === "git" &&
    item.marketplaceSource.source === repository);
  process.stdout.write(matches.length === 0 ? "missing" :
    (matches.length === 1 && exact.length === 1 ? "matching" : "conflict"));
  ' "$MARKETPLACE" "$REPOSITORY") || fail_target "Codex Marketplace inventory could not be validated."

  case "$MARKETPLACE_STATE" in
    matching) run_codex plugin marketplace upgrade "$MARKETPLACE" ;;
    missing) run_codex plugin marketplace add "$REPOSITORY" --ref "$REF" \
      --sparse .agents/plugins --sparse plugins/governed-engineering-skills
      ;;
    conflict) fail_target "Marketplace '$MARKETPLACE' conflicts with the required Git Marketplace '$REPOSITORY'. Remove or rename the conflicting source, then rerun." ;;
    *) fail_target "Unexpected Marketplace validation state '$MARKETPLACE_STATE'." ;;
  esac

  run_codex plugin add "$PLUGIN@$MARKETPLACE"
  run_codex plugin list --json | grep -q '"pluginId"[[:space:]]*:[[:space:]]*"governed-engineering-skills@governed-engineering"' \
    || fail_target "Codex did not report the expected installed Plugin."
  log "READY: $PLUGIN is installed from $MARKETPLACE. Start a new Codex task."
)

claude_marketplace_state() {
  # Entries are flat objects with string values; compact them, then isolate each object.
  objects=$(printf '%s' "$1" | tr -d '\n\r\t ' | grep -o '{[^{}]*}' || :)
  named=$(printf '%s\n' "$objects" | grep "\"name\":\"$CLAUDE_MARKETPLACE\"" || :)
  if [ -z "$named" ]; then
    printf 'missing'
  elif [ "$(printf '%s\n' "$named" | wc -l | tr -d ' ')" -eq 1 ] && {
    printf '%s' "$named" | grep -q "\"repo\":\"$CLAUDE_SOURCE\"" ||
      printf '%s' "$named" | grep -Eq "\"url\":\"https://github.com/$CLAUDE_SOURCE(\.git)?\""
  }; then
    printf 'matching'
  else
    printf 'conflict'
  fi
}

# Runs Anthropic's official native installer as the current user; it verifies the
# SHA-256 of the binary it downloads and refuses to run under sudo.
install_claude_cli() {
  log "Claude Code CLI 'claude' was not found. Installing Claude Code with the official installer."
  manual="Install Claude Code from $CLAUDE_INSTALL_DOCS, open a new terminal, then rerun this installer."
  command -v bash >/dev/null 2>&1 || fail_target "bash is required by the official Claude Code installer. $manual"
  has_downloader || fail_target "curl or wget is required to download the Claude Code installer. $manual"
  installer_script=$(mktemp "${TMPDIR:-/tmp}/claude-install.XXXXXX") \
    || fail_target "Could not create a temporary file for the Claude Code installer. $manual"
  # Download to a file first so an interrupted download never runs a partial script.
  if ! download_to "$CLAUDE_INSTALLER_URL" "$installer_script"; then
    rm -f -- "$installer_script"
    fail_target "Could not download the Claude Code installer from $CLAUDE_INSTALLER_URL. $manual"
  fi
  installer_status=0
  (CDPATH='' cd -- "$CODEX_WORKDIR" && bash "$installer_script") || installer_status=$?
  rm -f -- "$installer_script"
  [ "$installer_status" -eq 0 ] \
    || fail_target "The official Claude Code installer failed with exit code $installer_status. $manual"
}

install_claude() (
  set -e
  if ! CLAUDE_BIN=$(resolve_claude); then
    install_claude_cli
    CLAUDE_BIN=$(resolve_claude) \
      || fail_target "Claude Code was installed, but 'claude' was found neither on PATH nor at $HOME/.local/bin/claude. Open a new terminal, then rerun this installer."
  fi
  CLAUDE_MARKETPLACES=$(run_claude plugin marketplace list --json) \
    || fail_target "Claude Code Marketplace inventory could not be read. Update Claude Code, then rerun."
  case "$(claude_marketplace_state "$CLAUDE_MARKETPLACES")" in
    matching) run_claude plugin marketplace update "$CLAUDE_MARKETPLACE" \
      || fail_target "Claude Code could not update Marketplace '$CLAUDE_MARKETPLACE'." ;;
    missing) run_claude plugin marketplace add "$CLAUDE_SOURCE" \
      || fail_target "Claude Code could not add Marketplace '$CLAUDE_SOURCE'." ;;
    *) fail_target "Claude Code marketplace '$CLAUDE_MARKETPLACE' conflicts with the required source '$CLAUDE_SOURCE'. Remove it with 'claude plugin marketplace remove $CLAUDE_MARKETPLACE', then rerun." ;;
  esac
  run_claude plugin install "$CLAUDE_PLUGIN@$CLAUDE_MARKETPLACE" --scope user \
    || fail_target "Claude Code could not install $CLAUDE_PLUGIN@$CLAUDE_MARKETPLACE."
  run_claude plugin list --json | tr -d '\n\r\t ' | grep -q "\"id\":\"$CLAUDE_PLUGIN@$CLAUDE_MARKETPLACE\"" \
    || fail_target "Claude Code did not report the expected installed Plugin."
  log "READY: $CLAUDE_PLUGIN is installed from $CLAUDE_MARKETPLACE. Start a new Claude Code session."
  command -v claude >/dev/null 2>&1 \
    || log "Claude Code is installed at $CLAUDE_BIN. Open a new terminal to run 'claude' directly."
)

offer_discussion_picker_hook() {
  # The hook installer ships in the same cloned repository; nothing is downloaded.
  hook_package=discussion-picker-hook
  script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
  hook_installer=$(dirname -- "$(dirname -- "$script_dir")")/$hook_package/scripts/install.py
  if [ ! -f "$hook_installer" ]; then
    log "$hook_package was not found in this repository, so its Claude Code prompt hook was not offered."
    return 0
  fi
  python_command=
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then python_command=$candidate; break; fi
  done
  if [ -z "$python_command" ]; then
    log "Python 3 was not found, so $hook_package was not offered. Install it later with: python3 $hook_installer install"
    return 0
  fi
  if [ "$NON_INTERACTIVE" -eq 1 ]; then
    "$python_command" "$hook_installer" offer --non-interactive
  else
    "$python_command" "$hook_installer" offer
  fi
  [ "$?" -eq 0 ] || log "$hook_package setup did not complete. The Claude Code plugin itself is installed."
  return 0
}

# Call each target as a plain command: a `||` context would disable `set -e` inside it.
STATUS=0
set +e
if [ "$INSTALL_CODEX" -eq 1 ]; then
  install_codex
  [ "$?" -eq 0 ] || { STATUS=1; log "ERROR: Codex installation failed." >&2; }
fi
if [ "$INSTALL_CLAUDE" -eq 1 ]; then
  install_claude
  if [ "$?" -eq 0 ]; then
    offer_discussion_picker_hook
  else
    STATUS=1; log "ERROR: Claude Code installation failed." >&2
  fi
fi
exit "$STATUS"
