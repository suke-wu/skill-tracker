#!/usr/bin/env bash
# skill-tracker install script
# Usage: curl -fsSL https://raw.githubusercontent.com/suke-wu/skill-tracker/main/install.sh | sh

set -euo pipefail

INSTALL_DIR="$HOME/.local/lib/skill-tracker"
BIN_DIR="$HOME/.local/bin"
BIN_LINK="$BIN_DIR/skill-tracker"

REPO_URL="https://github.com/suke-wu/skill-tracker"
TMP_DIR=""

cleanup() {
    if [ -n "$TMP_DIR" ] && [ -d "$TMP_DIR" ]; then
        rm -rf "$TMP_DIR"
    fi
}
trap cleanup EXIT

echo "Installing skill-tracker..."

# Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# Download
TMP_DIR=$(mktemp -d)
if command -v git >/dev/null 2>&1; then
    git clone --depth 1 "$REPO_URL" "$TMP_DIR/skill-tracker" 2>/dev/null || {
        echo "Error: Failed to clone repository."
        exit 1
    }
    SRC_DIR="$TMP_DIR/skill-tracker"
else
    echo "Error: git is required for installation."
    exit 1
fi

# Copy files
cp "$SRC_DIR/skill-tracker" "$INSTALL_DIR/skill-tracker"
chmod +x "$INSTALL_DIR/skill-tracker"
cp -r "$SRC_DIR/src" "$INSTALL_DIR/src"

# Create symlink
ln -sf "$INSTALL_DIR/skill-tracker" "$BIN_LINK"

# Verify
if command -v skill-tracker >/dev/null 2>&1; then
    echo "skill-tracker installed successfully!"
    skill-tracker --version
    echo ""
    echo "Next step: Run 'skill-tracker init -g' to register the hook."
else
    echo "skill-tracker installed, but $BIN_DIR is not in PATH."
    echo "Add it: export PATH=\"$BIN_DIR:\$PATH\""
    echo "Then run: skill-tracker init -g"
fi
