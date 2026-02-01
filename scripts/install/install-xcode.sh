#!/bin/bash
#
# NotEz Development Tools - Xcode Command Line Tools Installer
# Installs Xcode Command Line Tools on macOS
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
echo "  Installing Xcode Command Line Tools"
echo "=========================================="
echo ""

# Check if already installed
if xcode-select -p &>/dev/null; then
    XCODE_PATH=$(xcode-select -p)
    if [ -d "$XCODE_PATH" ]; then
        echo -e "${GREEN}Xcode Command Line Tools are already installed!${NC}"
        echo "Path: $XCODE_PATH"
        xcodebuild -version 2>/dev/null || echo "CLT version installed"
        exit 0
    fi
fi

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo -e "${RED}Error: Xcode Command Line Tools can only be installed on macOS${NC}"
    exit 1
fi

echo "Xcode Command Line Tools are required for compiling native applications."
echo ""
echo -e "${BLUE}Starting installation...${NC}"
echo ""

# Method 1: Try softwareupdate (non-interactive)
echo "Attempting automatic installation via softwareupdate..."

# Create a temporary file to detect when CLT installation is triggered
TOUCH_FILE="/tmp/.com.apple.dt.CommandLineTools.installondemand.in-progress"
touch "$TOUCH_FILE"

# Find the CLT package
CLT_PACKAGE=$(softwareupdate -l 2>/dev/null | \
    grep -B 1 -E "Command Line Tools" | \
    awk -F"*" '/\*/ {print $2}' | \
    sed 's/^ Label: //' | \
    head -1)

if [ -n "$CLT_PACKAGE" ]; then
    echo "Found package: $CLT_PACKAGE"
    echo ""
    echo -e "${YELLOW}Installing... This may take several minutes.${NC}"

    if sudo softwareupdate -i "$CLT_PACKAGE" --verbose 2>&1; then
        rm -f "$TOUCH_FILE"
        echo ""
        echo -e "${GREEN}Xcode Command Line Tools installed successfully!${NC}"
        exit 0
    fi
fi

rm -f "$TOUCH_FILE"

# Method 2: Fall back to xcode-select (triggers GUI prompt)
echo ""
echo -e "${YELLOW}Automatic installation not available.${NC}"
echo "Opening installation dialog..."
echo ""

xcode-select --install 2>/dev/null || true

echo ""
echo "=========================================="
echo "  Action Required"
echo "=========================================="
echo ""
echo "A dialog window should have opened asking to install"
echo "Xcode Command Line Tools."
echo ""
echo "Please:"
echo "  1. Click 'Install' in the dialog"
echo "  2. Wait for the installation to complete"
echo "  3. Run this script again to verify installation"
echo ""
echo "Or run: ./scripts/install/check-system.sh"
echo ""

# Wait for user acknowledgment
read -p "Press Enter after installation completes..."

# Verify installation
if xcode-select -p &>/dev/null; then
    echo -e "${GREEN}Xcode Command Line Tools verified!${NC}"
    exit 0
else
    echo -e "${YELLOW}Installation may still be in progress.${NC}"
    echo "Please run check-system.sh after completion."
    exit 0
fi
