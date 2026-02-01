#!/bin/bash
#
# NotEz Development Tools - System Check
# Checks if required development tools are installed
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored status
print_status() {
    local status=$1
    local name=$2
    local version=$3

    if [ "$status" = "installed" ]; then
        echo -e "${GREEN}[INSTALLED]${NC} $name ${BLUE}($version)${NC}"
    elif [ "$status" = "missing" ]; then
        echo -e "${RED}[MISSING]${NC} $name"
    else
        echo -e "${YELLOW}[UNKNOWN]${NC} $name"
    fi
}

echo ""
echo "=========================================="
echo "  NotEz Development Tools - System Check"
echo "=========================================="
echo ""

# Track missing tools
MISSING_TOOLS=()

# Check macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo -e "${BLUE}Operating System:${NC} macOS"
    sw_vers | grep -E "ProductVersion|BuildVersion" | sed 's/^/  /'
    echo ""
else
    echo -e "${YELLOW}Warning:${NC} This script is optimized for macOS"
    echo ""
fi

echo "Checking development tools..."
echo ""

# 1. Check Xcode Command Line Tools
echo "1. Xcode Command Line Tools"
if xcode-select -p &>/dev/null; then
    XCODE_PATH=$(xcode-select -p)
    if [ -d "$XCODE_PATH" ]; then
        XCODE_VERSION=$(xcodebuild -version 2>/dev/null | head -1 || echo "CLT installed")
        print_status "installed" "Xcode Command Line Tools" "$XCODE_VERSION"
    else
        print_status "missing" "Xcode Command Line Tools"
        MISSING_TOOLS+=("xcode")
    fi
else
    print_status "missing" "Xcode Command Line Tools"
    MISSING_TOOLS+=("xcode")
fi
echo ""

# 2. Check Homebrew (optional but recommended)
echo "2. Homebrew (Package Manager)"
if command -v brew &>/dev/null; then
    BREW_VERSION=$(brew --version | head -1)
    print_status "installed" "Homebrew" "$BREW_VERSION"
else
    print_status "missing" "Homebrew (recommended)"
    MISSING_TOOLS+=("homebrew")
fi
echo ""

# 3. Check Python
echo "3. Python"
if command -v python3 &>/dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1)
    print_status "installed" "Python" "$PYTHON_VERSION"

    # Check pip
    if command -v pip3 &>/dev/null; then
        PIP_VERSION=$(pip3 --version | awk '{print $2}')
        print_status "installed" "  pip" "$PIP_VERSION"
    else
        print_status "missing" "  pip"
    fi
else
    print_status "missing" "Python 3"
    MISSING_TOOLS+=("python")
fi
echo ""

# 4. Check Rust
echo "4. Rust"
if command -v rustc &>/dev/null; then
    RUST_VERSION=$(rustc --version)
    print_status "installed" "Rust" "$RUST_VERSION"

    # Check cargo
    if command -v cargo &>/dev/null; then
        CARGO_VERSION=$(cargo --version)
        print_status "installed" "  Cargo" "$CARGO_VERSION"
    else
        print_status "missing" "  Cargo"
    fi
else
    print_status "missing" "Rust"
    MISSING_TOOLS+=("rust")
fi
echo ""

# 5. Check Node.js
echo "5. Node.js"
if command -v node &>/dev/null; then
    NODE_VERSION=$(node --version)
    print_status "installed" "Node.js" "$NODE_VERSION"

    # Check npm
    if command -v npm &>/dev/null; then
        NPM_VERSION=$(npm --version)
        print_status "installed" "  npm" "$NPM_VERSION"
    else
        print_status "missing" "  npm"
    fi
else
    print_status "missing" "Node.js"
    MISSING_TOOLS+=("nodejs")
fi
echo ""

# Summary
echo "=========================================="
echo "  Summary"
echo "=========================================="
echo ""

if [ ${#MISSING_TOOLS[@]} -eq 0 ]; then
    echo -e "${GREEN}All required development tools are installed!${NC}"
    echo ""
    echo "You can now build NotEz by running:"
    echo "  cd apps/desktop-ui && npm install && npm run tauri:dev"
    exit 0
else
    echo -e "${YELLOW}Missing tools: ${MISSING_TOOLS[*]}${NC}"
    echo ""
    echo "Run the following to install missing tools:"
    echo "  ./scripts/install/setup-all.sh"
    echo ""
    echo "Or install individually:"
    for tool in "${MISSING_TOOLS[@]}"; do
        echo "  ./scripts/install/install-${tool}.sh"
    done
    exit 1
fi
