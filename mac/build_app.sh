#!/bin/bash
# Builds Island.app + Island.dmg on a Mac: a private Python (python-build-standalone) + the island's packages + its
# files + the now-playing adapter. Usage: mac/build_app.sh [version]   ->  build/mac/Island.dmg
# The app keeps its code and your data in ~/Library/Application Support/Island (the bundle itself stays read-only).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VER="${1:-0.9.0}"
OUT="$ROOT/build/mac"
APP="$OUT/Island.app"
C="$APP/Contents"
R="$C/Resources"
rm -rf "$OUT"
mkdir -p "$C/MacOS" "$R"

echo "== Python"
case "$(uname -m)" in arm64) TRIPLE="aarch64-apple-darwin" ;; *) TRIPLE="x86_64-apple-darwin" ;; esac
URL=$(curl -fsSL -H "Accept: application/vnd.github+json" ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} \
      https://api.github.com/repos/astral-sh/python-build-standalone/releases/latest |
      python3 -c "import json,re,sys
a=[x['browser_download_url'] for x in json.load(sys.stdin)['assets']
   if re.match(r'cpython-3\.13\.\d+\+\d+-$TRIPLE-install_only_stripped\.tar\.gz$', x['name'])]
print(a[0])")
echo "   $URL"
curl -fsSL -o "$OUT/python.tar.gz" "$URL"
tar -xzf "$OUT/python.tar.gz" -C "$R"
rm "$OUT/python.tar.gz"
PY="$R/python/bin/python3"
"$PY" -m pip install --quiet --no-cache-dir --disable-pip-version-check -r "$ROOT/requirements-mac.txt"
"$PY" "$ROOT/mac/trim_qt_mac.py" "$R/python" || echo "   (trim skipped)"
find "$R/python" -name "__pycache__" -type d -prune -exec rm -rf {} +

echo "== Island files"
mkdir -p "$R/island"
git -C "$ROOT" ls-files | grep -v -E '^(installer/|\.github/|mac/RESEARCH\.md|mac/ci_|mac/build_|requirements\.txt$)' |
while read -r f; do mkdir -p "$R/island/$(dirname "$f")"; cp "$ROOT/$f" "$R/island/$f"; done
mkdir -p "$R/island/mac"
cp -R "$ROOT/mac/vendor" "$R/island/mac/vendor"
: > "$R/island/SHARED_COPY"                              # updates itself from GitHub like the Windows installs
echo "$VER" > "$R/island/.bundle-version"

echo "== App"
cat > "$C/MacOS/Island" <<'SH'
#!/bin/bash
# Island's launcher: puts the island's code in Application Support (your data lives there too; a new app version
# refreshes the code, never your settings or plans), then runs it with the app's own Python.
C="$(cd "$(dirname "$0")/.." && pwd)"
R="$C/Resources"
DATA="$HOME/Library/Application Support/Island"
mkdir -p "$DATA"
if [ ! -f "$DATA/island2.py" ] || ! cmp -s "$R/island/.bundle-version" "$DATA/.bundle-version"; then
  /usr/bin/rsync -a "$R/island/" "$DATA/"
fi
export ISLAND_APP="$(cd "$C/.." && pwd)"
cd "$DATA"
exec -a Island "$R/python/bin/python3" "$DATA/island2.py" "$@"
SH
chmod +x "$C/MacOS/Island"

cat > "$C/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Island</string>
  <key>CFBundleDisplayName</key><string>Island</string>
  <key>CFBundleIdentifier</key><string>com.island.notch</string>
  <key>CFBundleExecutable</key><string>Island</string>
  <key>CFBundleIconFile</key><string>Island</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VER</string>
  <key>CFBundleVersion</key><string>$VER</string>
  <key>LSMinimumSystemVersion</key><string>14.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSAppleEventsUsageDescription</key><string>Island reads the volume and controls your music player.</string>
  <key>NSCameraUsageDescription</key><string>The Mirror tab shows your camera in the notch, only while it's open.</string>
  <key>NSLocalNetworkUsageDescription</key><string>Island's phone deck lets your phone or tablet on the same Wi-Fi control the music and timers.</string>
</dict></plist>
PL

echo "== Icon"
ICS="$OUT/Island.iconset"
mkdir -p "$ICS"
"$PY" - "$ROOT/installer/logo.svg" "$ICS" <<'PYI'
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
app = QGuiApplication([])
svg, out = QSvgRenderer(sys.argv[1]), sys.argv[2]
for s in (16, 32, 128, 256, 512):
    for k in (1, 2):
        px = s * k
        img = QImage(px, px, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        m = int(px * 0.09)                       # macOS icons leave a margin around the art
        from PySide6.QtCore import QRectF
        svg.render(p, QRectF(m, m, px - 2 * m, px - 2 * m))
        p.end()
        img.save(f"{out}/icon_{s}x{s}{'@2x' if k == 2 else ''}.png")
PYI
iconutil -c icns "$ICS" -o "$R/Island.icns"
rm -rf "$ICS"

echo "== Sign (ad-hoc) + DMG"
codesign --force --deep --sign - "$APP"
codesign --verify --deep "$APP"
STAGE="$OUT/dmg"
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -quiet -volname "Island" -srcfolder "$STAGE" -ov -format UDZO "$OUT/Island.dmg"
rm -rf "$STAGE"
du -sh "$APP" "$OUT/Island.dmg"
