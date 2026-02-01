#!/bin/bash
#
# NotEz Development Tools - Homebrew Installer
# Installs Homebrew package manager on macOS
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo "=========================================="
echo "  Installing Homebrew"
echo "=========================================="
echo ""

# Check if already installed
if command -v brew &>/dev/null; then
    echo -e "${GREEN}Homebrew is already installed!${NC}"
    brew --version
    echo ""
    echo "Updating Homebrew..."
    brew update
    exit 0
fi

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo -e "${RED}Error: This script is for macOS only${NC}"
    echo "For Linux, use your system's package manager (apt, yum, etc.)"
    exit 1
fi

# Check for Xcode CLT first
if ! xcode-select -p &>/dev/null; then
    echo -e "${YELLOW}Xcode Command Line Tools are required first.${NC}"
    echo "Please run: ./scripts/install/install-xcode.sh"
    exit 1
fi

echo "Homebrew is the package manager for macOS."
echo "It makes installing development tools easy."
echo ""
echo -e "${BLUE}Starting installation...${NC}"
echo ""

# Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Add Homebrew to PATH for Apple Silicon Macs
if [[ $(uname -m) == "arm64" ]]; then
    echo ""
    echo "Detected Apple Silicon Mac. Configuring PATH..."

    BREW_PATH='eval "$(/opt/homebrew/bin/brew shellenv)"'

    # Add to .zprofile if it exists or create it
    if [ -f "$HOME/.zprofile" ]; then
        if ! grep -q "homebrew" "$HOME/.zprofile"; then
            echo "$BREW_PATH" >> "$HOME/.zprofile"
        fi
    else
        echo "$BREW_PATH" >> "$HOME/.zprofile"
    fi

    # Also add to .bash_profile for bash users
    if [ -f "$HOME/.bash_profile" ]; then
        if ! grep -q "homebrew" "$HOME/.bash_profile"; then
            echo "$BREW_PATH" >> "$HOME/.bash_profile"
        fi
    fi

    # Source it for current session
    eval "$(/opt/homebrew/bin/brew shellenv)"
fi

echo ""
echo -e "${GREEN}Homebrew installed successfully!${NC}"
brew --version
echo ""
echo "You may need to restart your terminal or run:"
echo '  eval "$(/opt/homebrew/bin/brew shellenv)"'
