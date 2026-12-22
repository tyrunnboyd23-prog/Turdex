
#!/usr/bin/env bash
# TurDex Universal Installer
# GitHub: tyrunnboyd23-prog/Turdex

set -Eeuo pipefail

REPO="tyrunnboyd23-prog/Turdex"
BRANCH="main"
INSTALL_DIR="$HOME/.local/share/turdex"
BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/TurDexApps"
TEMP_DIR="$(mktemp -d)"

ORANGE='\033[38;5;208m'
RESET='\033[0m'

info() { echo -e "${ORANGE}[TurDex]${RESET} $1"; }
fail() { echo "[TurDex ERROR] $1"; exit 1; }

cleanup() { rm -rf "$TEMP_DIR"; }
trap cleanup EXIT

clear 2>/dev/null || true

echo -e "${ORANGE}"
cat <<'ART'
 _____            ____
|_   _|   _ _ __ |  _ \  _____  __
  | || | | | '__|| | | |/ _ \ \/ /
  | || |_| | |   | |_| |  __/>  <
  |_| \__,_|_|   |____/ \___/_/\_\
ART
echo -e "${RESET}"
echo "Universal Installer"
echo

# Detect Termux or Linux
if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux/files/usr" ]; then
    PLATFORM="termux"
else
    PLATFORM="linux"
fi

info "Platform: $PLATFORM"

# Dependencies
if [ "$PLATFORM" = "termux" ]; then
    command -v pkg >/dev/null || fail "Termux package manager not found."
    pkg update -y
    pkg install -y python git
else
    command -v python3 >/dev/null || fail "Python 3 is required."
    command -v git >/dev/null || fail "Git is required."
fi

# Download
info "Downloading TurDex..."
git clone --depth 1 --branch "$BRANCH" \
    "https://github.com/$REPO.git" "$TEMP_DIR/repo" ||
    fail "Download failed. Check that the repository is public."

[ -f "$TEMP_DIR/repo/turdex.py" ] ||
    fail "turdex.py was not found in the repository root."

# Back up existing installation
if [ -d "$INSTALL_DIR" ]; then
    BACKUP="$INSTALL_DIR.backup.$(date +%Y%m%d-%H%M%S)"
    info "Backing up existing installation..."
    mv "$INSTALL_DIR" "$BACKUP"
fi

# Install files
mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$APP_DIR"
cp -a "$TEMP_DIR/repo/." "$INSTALL_DIR/"

# Python environment
PYTHON="$(command -v python3 || command -v python)"
info "Creating Python environment..."
"$PYTHON" -m venv "$INSTALL_DIR/.venv"

VENV_PYTHON="$INSTALL_DIR/.venv/bin/python"

info "Installing Python dependencies..."
"$VENV_PYTHON" -m pip install --upgrade pip

if [ -f "$INSTALL_DIR/requirements.txt" ]; then
    "$VENV_PYTHON" -m pip install -r "$INSTALL_DIR/requirements.txt"
fi

"$VENV_PYTHON" -m pip install textual

# Launcher
cat > "$BIN_DIR/turdex" <<EOF
#!/bin/sh
exec "$VENV_PYTHON" "$INSTALL_DIR/turdex.py" "\$@"
EOF

chmod +x "$BIN_DIR/turdex"

# PATH configuration
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    if [ -f "$rc" ] && ! grep -qF '$HOME/.local/bin' "$rc"; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$rc"
    fi
done

echo
info "TurDex installed successfully!"
echo
echo "Launch: turdex"
echo "Custom apps: ~/TurDexApps"
echo "Installation: $INSTALL_DIR"
echo

case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "Run this if turdex is not found:"
       echo 'export PATH="$HOME/.local/bin:$PATH"' ;;
esac
