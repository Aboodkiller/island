#!/bin/bash
# Builds mediaremote-adapter (BSD-3, github.com/ungive/mediaremote-adapter) into mac/vendor/:
# MediaRemoteAdapter.framework + mediaremote-adapter.pl. Island reads "now playing" through it on macOS 15.4+.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REV="9e9dcbe4f05e322a35e818c256b3e960c3a74f28"
SRC="${TMPDIR:-/tmp}/mediaremote-adapter"
rm -rf "$SRC"
git clone --quiet https://github.com/ungive/mediaremote-adapter.git "$SRC"
git -C "$SRC" checkout --quiet "$REV"
cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" >/dev/null
cmake --build "$SRC/build" --config Release -j 4 >/dev/null
mkdir -p "$HERE/vendor"
rm -rf "$HERE/vendor/MediaRemoteAdapter.framework"
cp -R "$SRC/build/MediaRemoteAdapter.framework" "$HERE/vendor/"
cp "$SRC/bin/mediaremote-adapter.pl" "$HERE/vendor/"
cp "$SRC/LICENSE" "$HERE/vendor/LICENSE-mediaremote-adapter"
if [ -f "$SRC/build/MediaRemoteAdapterTestClient" ]; then cp "$SRC/build/MediaRemoteAdapterTestClient" "$HERE/vendor/"; fi
echo "mediaremote-adapter built into $HERE/vendor"
