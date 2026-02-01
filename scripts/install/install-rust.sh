#!/bin/bash
#
# NotEz Development Tools - Rust Installer
# Installs Rust via rustup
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
echo "  Installing Rust"
echo "=========================================="
echo ""

# Check if already installed
if command -v rustc &>/dev/null; then
    echo -e "${GREEN}Rust is already installed!${NC}"
    rustc --version
    cargo --version
    echo ""
    echo "Updating Rust..."
    rustup update stable
    exit 0
fi

# Check for Xcode CLT on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    if ! xcode-select -p &>/dev/null; then
        echo -e "${YELLOW}Xcode Command Line Tools are required first.${NC}"
        echo "Please run: ./scripts/install/install-xcode.sh"
        exit 1
    fi
fi

echo "Rust is required for building Tauri applications."
echo "This will install Rust via rustup (the official installer)."
echo ""
echo -e "${BLUE}Starting installation...${NC}"
echo ""

# Install Rust via rustup
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y

# Source cargo env for current session
source "$HOME/.cargo/env" 2>/dev/null || true

echo ""
echo -e "${GREEN}Rust installed successfully!${NC}"
echo ""

# Verify installation
if command -v rustc &>/dev/null; then
    rustc --version
    cargo --version
else
    # Try sourcing again
    export PATH="$HOME/.cargo/bin:$PATH"
    if command -v rustc &>/dev/null; then
        rustc --version
        cargo --version
    else
        echo -e "${YELLOW}Rust installed but not in PATH.${NC}"
        echo "Please restart your terminal or run:"
        echo '  source "$HOME/.cargo/env"'
    fi
fi

echo ""
echo "Installing additional Rust targets for Tauri..."

# Add wasm target (sometimes needed)
rustup target add wasm32-unknown-unknown 2>/dev/null || true

echo ""
echo -e "${GREEN}Rust setup complete!${NC}"
echo ""
echo "Note: You may need to restart your terminal for changes to take effect."
