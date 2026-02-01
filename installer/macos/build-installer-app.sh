#!/bin/bash
#
# NotEz Development Tools - Installer App Builder
# Creates a double-clickable .app that runs the installation
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
APP_NAME="Install NotEz Dev Tools"
OUTPUT_DIR="$SCRIPT_DIR/dist"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo -e "${BLUE}Building Installer App...${NC}"
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Create the app bundle structure
APP_BUNDLE="$OUTPUT_DIR/${APP_NAME}.app"
rm -rf "$APP_BUNDLE"
mkdir -p "$APP_BUNDLE/Contents/MacOS"
mkdir -p "$APP_BUNDLE/Contents/Resources"

# Create Info.plist
cat > "$APP_BUNDLE/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>launcher</string>
    <key>CFBundleIdentifier</key>
    <string>com.notez.devtools.installer</string>
    <key>CFBundleName</key>
    <string>Install NotEz Dev Tools</string>
    <key>CFBundleDisplayName</key>
    <string>Install NotEz Dev Tools</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>LSMinimumSystemVersion</key>
    <string>11.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

# Create the launcher script
cat > "$APP_BUNDLE/Contents/MacOS/launcher" << 'LAUNCHER_EOF'
#!/bin/bash
#
# NotEz Dev Tools Installer Launcher
#

# Get the app bundle path
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
RESOURCES_DIR="$APP_DIR/Resources"

# Create a temporary directory for the installer
TEMP_DIR=$(mktemp -d)
trap "rm -rf $TEMP_DIR" EXIT

# Copy install scripts to temp
cp -r "$RESOURCES_DIR/install" "$TEMP_DIR/"
chmod +x "$TEMP_DIR/install/"*.sh

# Open Terminal and run the installer
osascript << EOF
tell application "Terminal"
    activate
    set newTab to do script "cd '$TEMP_DIR/install' && ./setup-all.sh; echo ''; echo 'Press any key to close...'; read -n 1"
    repeat
        delay 1
        if not busy of newTab then exit repeat
    end repeat
end tell
EOF
LAUNCHER_EOF

chmod +x "$APP_BUNDLE/Contents/MacOS/launcher"

# Copy install scripts to Resources
cp -r "$PROJECT_ROOT/scripts/install" "$APP_BUNDLE/Contents/Resources/"
chmod +x "$APP_BUNDLE/Contents/Resources/install/"*.sh

# Create a simple icon (using built-in tools)
# This creates a basic icon - for production, you'd use a proper .icns file
cat > "/tmp/icon_creation.py" << 'ICON_EOF'
# This would create an icon, but requires additional tools
# For now, the app will use default icon
print("Icon creation skipped - using default icon")
ICON_EOF
python3 /tmp/icon_creation.py 2>/dev/null || true
rm -f /tmp/icon_creation.py

echo ""
echo -e "${GREEN}Installer App created successfully!${NC}"
echo ""
echo "Output: $APP_BUNDLE"
echo ""
echo "Users can double-click this app to install all development tools."
echo ""
echo "To distribute, you can:"
echo "  1. Zip the .app: zip -r '${APP_NAME}.zip' '${APP_NAME}.app'"
echo "  2. Create a DMG (optional)"
echo ""
