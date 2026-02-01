#!/bin/bash
#
# NotEz Development Tools - Python Installer
# Installs Python 3.11+ on macOS
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

REQUIRED_MAJOR=3
REQUIRED_MINOR=9

echo ""
echo "=========================================="
echo "  Installing Python"
echo "=========================================="
echo ""

# Function to check Python version
check_python_version() {
    if command -v python3 &>/dev/null; then
        VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
        MAJOR=$(echo $VERSION | cut -d. -f1)
        MINOR=$(echo $VERSION | cut -d. -f2)

        if [ "$MAJOR" -ge "$REQUIRED_MAJOR" ] && [ "$MINOR" -ge "$REQUIRED_MINOR" ]; then
            return 0
        fi
    fi
    return 1
}

# Check if already installed with correct version
if check_python_version; then
    echo -e "${GREEN}Python is already installed with a compatible version!${NC}"
    python3 --version
    pip3 --version 2>/dev/null || echo "pip3 not found"
    exit 0
fi

echo "Python ${REQUIRED_MAJOR}.${REQUIRED_MINOR}+ is required for NotEz."
echo ""

# Determine installation method
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS installation

    if command -v brew &>/dev/null; then
        echo -e "${BLUE}Installing Python via Homebrew...${NC}"
        echo ""

        # Install Python
        brew install python@3.11

        # Link it
        brew link python@3.11 --force 2>/dev/null || true

        echo ""
        echo -e "${GREEN}Python installed successfully!${NC}"
        python3 --version
        pip3 --version

    else
        echo -e "${YELLOW}Homebrew not found. Installing Python from python.org...${NC}"
        echo ""

        # Download Python installer
        PYTHON_VERSION="3.11.7"
        PKG_NAME="python-${PYTHON_VERSION}-macos11.pkg"
        DOWNLOAD_URL="https://www.python.org/ftp/python/${PYTHON_VERSION}/${PKG_NAME}"

        echo "Downloading Python ${PYTHON_VERSION}..."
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
        echo "The Python installer should have opened."
        echo "Please complete the installation wizard."
        echo ""
        read -p "Press Enter after installation completes..."

        # Clean up
        rm -f "/tmp/${PKG_NAME}"
    fi

elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux installation
    echo -e "${BLUE}Detecting Linux distribution...${NC}"

    if command -v apt-get &>/dev/null; then
        echo "Using apt (Debian/Ubuntu)..."
        sudo apt-get update
        sudo apt-get install -y python3 python3-pip python3-venv

    elif command -v dnf &>/dev/null; then
        echo "Using dnf (Fedora)..."
        sudo dnf install -y python3 python3-pip

    elif command -v yum &>/dev/null; then
        echo "Using yum (CentOS/RHEL)..."
        sudo yum install -y python3 python3-pip

    elif command -v pacman &>/dev/null; then
        echo "Using pacman (Arch)..."
        sudo pacman -S --noconfirm python python-pip

    else
        echo -e "${RED}Could not detect package manager.${NC}"
        echo "Please install Python 3.9+ manually."
        exit 1
    fi

    echo ""
    echo -e "${GREEN}Python installed successfully!${NC}"
    python3 --version
    pip3 --version

else
    echo -e "${RED}Unsupported operating system: $OSTYPE${NC}"
    echo "Please install Python 3.9+ manually from https://www.python.org"
    exit 1
fi

# Verify installation
echo ""
echo "Verifying installation..."
if check_python_version; then
    echo -e "${GREEN}Python installation verified!${NC}"
else
    echo -e "${YELLOW}Python installed but may require terminal restart.${NC}"
    echo "Please restart your terminal and run check-system.sh"
fi
