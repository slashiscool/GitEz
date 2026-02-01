#!/bin/bash
#
# NotEz Development Tools - Node.js Installer
# Installs Node.js 18+ LTS
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

REQUIRED_MAJOR=18

echo ""
echo "=========================================="
echo "  Installing Node.js"
echo "=========================================="
echo ""

# Function to check Node.js version
check_node_version() {
    if command -v node &>/dev/null; then
        VERSION=$(node -v | sed 's/v//' | cut -d. -f1)
        if [ "$VERSION" -ge "$REQUIRED_MAJOR" ]; then
            return 0
        fi
    fi
    return 1
}

# Check if already installed with correct version
if check_node_version; then
    echo -e "${GREEN}Node.js is already installed with a compatible version!${NC}"
    node --version
    npm --version
    exit 0
fi

echo "Node.js ${REQUIRED_MAJOR}+ is required for NotEz."
echo ""

# Determine installation method
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS installation

    if command -v brew &>/dev/null; then
        echo -e "${BLUE}Installing Node.js via Homebrew...${NC}"
        echo ""

        # Install Node.js LTS
        brew install node@20

        # Link it
        brew link node@20 --force 2>/dev/null || true

        echo ""
        echo -e "${GREEN}Node.js installed successfully!${NC}"
        node --version
        npm --version

    else
        echo -e "${YELLOW}Homebrew not found. Installing Node.js from nodejs.org...${NC}"
        echo ""

        # Determine architecture
        if [[ $(uname -m) == "arm64" ]]; then
            ARCH="arm64"
        else
            ARCH="x64"
        fi

        NODE_VERSION="20.10.0"
        PKG_NAME="node-v${NODE_VERSION}.pkg"
        DOWNLOAD_URL="https://nodejs.org/dist/v${NODE_VERSION}/${PKG_NAME}"

        echo "Downloading Node.js ${NODE_VERSION}..."
        curl -L -o "/tmp/${PKG_NAME}" "$DOWNLOAD_URL"

        echo ""
        echo "Opening installer..."
        echo "Please follow the installation prompts."
        echo ""

        # Open the installer
        open "/tmp/${PKG_NAME}"

        echo "=========================================="
        echo "  Action Required"
        echo "=========================================="
        echo ""
        echo "The Node.js installer should have opened."
        echo "Please complete the installation wizard."
        echo ""
        read -p "Press Enter after installation completes..."

        # Clean up
        rm -f "/tmp/${PKG_NAME}"
    fi

elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux installation using NodeSource
    echo -e "${BLUE}Installing Node.js via NodeSource...${NC}"
    echo ""

    # Install Node.js 20.x
    if command -v apt-get &>/dev/null; then
        echo "Setting up NodeSource repository (Debian/Ubuntu)..."
        curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
        sudo apt-get install -y nodejs

    elif command -v dnf &>/dev/null; then
        echo "Setting up NodeSource repository (Fedora)..."
        curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash -
        sudo dnf install -y nodejs

    elif command -v yum &>/dev/null; then
        echo "Setting up NodeSource repository (CentOS/RHEL)..."
        curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo bash -
        sudo yum install -y nodejs

    elif command -v pacman &>/dev/null; then
        echo "Using pacman (Arch)..."
        sudo pacman -S --noconfirm nodejs npm

    else
        echo -e "${RED}Could not detect package manager.${NC}"
        echo "Please install Node.js 18+ manually from https://nodejs.org"
        exit 1
    fi

    echo ""
    echo -e "${GREEN}Node.js installed successfully!${NC}"
    node --version
    npm --version

else
    echo -e "${RED}Unsupported operating system: $OSTYPE${NC}"
    echo "Please install Node.js 18+ manually from https://nodejs.org"
    exit 1
fi

# Verify installation
echo ""
echo "Verifying installation..."
if check_node_version; then
    echo -e "${GREEN}Node.js installation verified!${NC}"
else
    echo -e "${YELLOW}Node.js installed but may require terminal restart.${NC}"
    echo "Please restart your terminal and run check-system.sh"
fi
