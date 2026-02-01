#!/bin/bash
#
# NotEz Development Tools - Package Builder
# Builds a macOS .pkg installer
#

set -e

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
OUTPUT_DIR="$SCRIPT_DIR/dist"

# Package info
PKG_NAME="NotEz-DevTools"
PKG_VERSION="1.0.0"
PKG_IDENTIFIER="com.notez.devtools"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo ""
echo -e "${BLUE}=========================================${NC}"
echo -e "${BLUE}  NotEz Dev Tools Package Builder${NC}"
echo -e "${BLUE}=========================================${NC}"
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "Error: This script must be run on macOS"
    exit 1
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf "$BUILD_DIR"
rm -rf "$OUTPUT_DIR"
mkdir -p "$BUILD_DIR/scripts"
mkdir -p "$BUILD_DIR/resources"
mkdir -p "$BUILD_DIR/payload"
mkdir -p "$OUTPUT_DIR"

# Copy scripts
echo "Preparing installation scripts..."
cp "$SCRIPT_DIR/scripts/preinstall" "$BUILD_DIR/scripts/"
cp "$SCRIPT_DIR/scripts/postinstall" "$BUILD_DIR/scripts/"
chmod +x "$BUILD_DIR/scripts/"*

# Copy resources
echo "Preparing installer resources..."
cp "$SCRIPT_DIR/resources/"*.html "$BUILD_DIR/resources/"

# Create placeholder payload (we mainly use postinstall script)
mkdir -p "$BUILD_DIR/payload/usr/local/notez-devtools"
echo "$PKG_VERSION" > "$BUILD_DIR/payload/usr/local/notez-devtools/version"

# Copy the shell install scripts for manual use
cp -r "$PROJECT_ROOT/scripts/install" "$BUILD_DIR/payload/usr/local/notez-devtools/"
chmod +x "$BUILD_DIR/payload/usr/local/notez-devtools/install/"*.sh

# Build component package
echo ""
echo "Building component package..."
pkgbuild \
    --root "$BUILD_DIR/payload" \
    --scripts "$BUILD_DIR/scripts" \
    --identifier "$PKG_IDENTIFIER" \
    --version "$PKG_VERSION" \
    --install-location "/" \
    "$BUILD_DIR/notez-devtools.pkg"

# Copy distribution.xml and update it
cp "$SCRIPT_DIR/distribution.xml" "$BUILD_DIR/"

# Build product archive (final .pkg with GUI)
echo ""
echo "Building final installer package..."
productbuild \
    --distribution "$BUILD_DIR/distribution.xml" \
    --resources "$BUILD_DIR/resources" \
    --package-path "$BUILD_DIR" \
    "$OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}.pkg"

# Clean up build directory
echo ""
echo "Cleaning up..."
rm -rf "$BUILD_DIR"

# Done
echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}  Package built successfully!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "Output: $OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}.pkg"
echo ""
echo "To install, double-click the .pkg file or run:"
echo "  sudo installer -pkg $OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}.pkg -target /"
echo ""

# Optionally sign the package (requires Developer ID)
if [ -n "$DEVELOPER_ID" ]; then
    echo "Signing package with Developer ID..."
    productsign \
        --sign "Developer ID Installer: $DEVELOPER_ID" \
        "$OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}.pkg" \
        "$OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}-signed.pkg"
    mv "$OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}-signed.pkg" "$OUTPUT_DIR/${PKG_NAME}-${PKG_VERSION}.pkg"
    echo "Package signed successfully!"
fi
