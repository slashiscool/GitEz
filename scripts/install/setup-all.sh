#!/bin/bash
#
# NotEz Development Tools - Complete Setup
# Installs all required development tools for NotEz
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
echo -e "${CYAN}"
echo "  ╔═══════════════════════════════════════════════════════════╗"
echo "  ║                                                           ║"
echo "  ║     ███╗   ██╗ ██████╗ ████████╗███████╗███████╗         ║"
echo "  ║     ████╗  ██║██╔═══██╗╚══██╔══╝██╔════╝╚══███╔╝         ║"
echo "  ║     ██╔██╗ ██║██║   ██║   ██║   █████╗    ███╔╝          ║"
echo "  ║     ██║╚██╗██║██║   ██║   ██║   ██╔══╝   ███╔╝           ║"
echo "  ║     ██║ ╚████║╚██████╔╝   ██║   ███████╗███████╗         ║"
echo "  ║     ╚═╝  ╚═══╝ ╚═════╝    ╚═╝   ╚══════╝╚══════╝         ║"
echo "  ║                                                           ║"
echo "  ║           Development Tools Setup                         ║"
echo "  ║                                                           ║"
echo "  ╚═══════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""

# Function to run installer
run_installer() {
    local name=$1
    local script=$2

    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  Installing: ${name}${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    if [ -f "$SCRIPT_DIR/$script" ]; then
        chmod +x "$SCRIPT_DIR/$script"
        "$SCRIPT_DIR/$script"
    else
        echo -e "${RED}Error: Script not found: $script${NC}"
        return 1
    fi
}

# Track results
RESULTS=()

# Check OS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo -e "${YELLOW}Warning: This setup is optimized for macOS.${NC}"
    echo "Some features may work differently on other platforms."
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
fi

echo "This script will install the following development tools:"
echo ""
echo "  1. Xcode Command Line Tools (macOS only)"
echo "  2. Homebrew Package Manager (macOS only)"
echo "  3. Python 3.9+"
echo "  4. Rust (via rustup)"
echo "  5. Node.js 18+"
echo ""
echo "After installation, it will set up the NotEz project."
echo ""
echo -e "${YELLOW}Note: Some installations may require administrator (sudo) access.${NC}"
echo ""
read -p "Press Enter to begin installation, or Ctrl+C to cancel..."

# 1. Xcode Command Line Tools (macOS only)
if [[ "$OSTYPE" == "darwin"* ]]; then
    if run_installer "Xcode Command Line Tools" "install-xcode.sh"; then
        RESULTS+=("Xcode CLT: ✓")
    else
        RESULTS+=("Xcode CLT: ✗")
    fi

    # 2. Homebrew (macOS only)
    if run_installer "Homebrew" "install-homebrew.sh"; then
        RESULTS+=("Homebrew: ✓")
        # Source brew for this session
        eval "$(/opt/homebrew/bin/brew shellenv)" 2>/dev/null || \
        eval "$(/usr/local/bin/brew shellenv)" 2>/dev/null || true
    else
        RESULTS+=("Homebrew: ✗")
    fi
fi

# 3. Python
if run_installer "Python" "install-python.sh"; then
    RESULTS+=("Python: ✓")
else
    RESULTS+=("Python: ✗")
fi

# 4. Rust
if run_installer "Rust" "install-rust.sh"; then
    RESULTS+=("Rust: ✓")
    # Source cargo for this session
    source "$HOME/.cargo/env" 2>/dev/null || true
else
    RESULTS+=("Rust: ✗")
fi

# 5. Node.js
if run_installer "Node.js" "install-nodejs.sh"; then
    RESULTS+=("Node.js: ✓")
else
    RESULTS+=("Node.js: ✗")
fi

# Summary
echo ""
echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}  Installation Summary${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for result in "${RESULTS[@]}"; do
    if [[ $result == *"✓"* ]]; then
        echo -e "  ${GREEN}$result${NC}"
    else
        echo -e "  ${RED}$result${NC}"
    fi
done

echo ""

# Check if all installations succeeded
FAILED=false
for result in "${RESULTS[@]}"; do
    if [[ $result == *"✗"* ]]; then
        FAILED=true
        break
    fi
done

if [ "$FAILED" = true ]; then
    echo -e "${YELLOW}Some installations may have failed.${NC}"
    echo "Please check the output above and run individual installers if needed."
    echo ""
    echo "You can also run ./scripts/install/check-system.sh to verify."
else
    echo -e "${GREEN}All development tools installed successfully!${NC}"
    echo ""

    # Set up NotEz project
    echo "Would you like to set up the NotEz project now?"
    echo "This will install npm and pip dependencies."
    echo ""
    read -p "Set up project? (y/n) " -n 1 -r
    echo

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

        echo ""
        echo -e "${BLUE}Setting up NotEz project...${NC}"
        echo ""

        # Install npm dependencies
        echo "Installing frontend dependencies..."
        cd "$PROJECT_ROOT/apps/desktop-ui"
        npm install

        # Set up Python environment
        echo ""
        echo "Setting up Python audio engine..."
        cd "$PROJECT_ROOT/services/audio-engine"
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
        deactivate

        echo ""
        echo -e "${GREEN}NotEz project setup complete!${NC}"
    fi
fi

echo ""
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}  Next Steps${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "To run NotEz in development mode:"
echo ""
echo "  1. Start the audio engine:"
echo "     cd services/audio-engine"
echo "     source venv/bin/activate"
echo "     python main.py"
echo ""
echo "  2. In a new terminal, start the UI:"
echo "     cd apps/desktop-ui"
echo "     npm run tauri:dev"
echo ""
echo -e "${YELLOW}Note: You may need to restart your terminal for all changes to take effect.${NC}"
echo ""
