#!/usr/bin/env bash
set -euo pipefail

# Build fnOS .fpk package for arm64 or x86_64
# Usage: ./scripts/build-fpk.sh [arm64|x86_64] [version]

TARGET_ARCH="${1:-arm64}"
VERSION="${2:-1.0.0}"
FNPACK_VERSION="1.2.1"

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BUILD_DIR="$ROOT_DIR/build/fpk-${TARGET_ARCH}"
DIST_DIR="$ROOT_DIR/dist"
mkdir -p "$BUILD_DIR" "$DIST_DIR"

HOST_ARCH="$(uname -m)"
case "$HOST_ARCH" in
  x86_64|amd64) FNPACK_ARCH="amd64" ;;
  aarch64|arm64) FNPACK_ARCH="arm64" ;;
  *) echo "Unsupported host arch: $HOST_ARCH" >&2; exit 1 ;;
esac

FNPACK_BIN="${FNPACK_BIN:-$ROOT_DIR/build/fnpack}"
if [ ! -x "$FNPACK_BIN" ]; then
  echo "-> Downloading fnpack ${FNPACK_VERSION} (${FNPACK_ARCH})..."
  curl -4 -fsSL "https://static2.fnnas.com/fnpack/fnpack-${FNPACK_VERSION}-linux-${FNPACK_ARCH}" -o "$FNPACK_BIN"
  chmod +x "$FNPACK_BIN"
fi

case "$TARGET_ARCH" in
  arm64|aarch64|arm)
    MANIFEST_ARCH="aarch64"
    MANIFEST_PLATFORM="arm"
    OUT_SUFFIX="arm64"
    ;;
  x86_64|amd64|x86)
    MANIFEST_ARCH="x86_64"
    MANIFEST_PLATFORM="x86"
    OUT_SUFFIX="x86_64"
    ;;
  *)
    echo "Usage: $0 [arm64|x86_64] [version]" >&2
    exit 1
    ;;
esac

PKG_DIR="$BUILD_DIR/agy_panel"
rm -rf "$PKG_DIR"
mkdir -p "$PKG_DIR/app/ui/images" "$PKG_DIR/app/server" "$PKG_DIR/app/www" "$PKG_DIR/cmd" "$PKG_DIR/config" "$PKG_DIR/wizard"

# Render manifest
sed -e "s/{{VERSION}}/${VERSION}/g" \
    -e "s/{{ARCH}}/${MANIFEST_ARCH}/g" \
    -e "s/{{PLATFORM}}/${MANIFEST_PLATFORM}/g" \
    "$ROOT_DIR/fpk/manifest.template" > "$PKG_DIR/manifest"

# Copy icons (original AGY Panel icons)
cp "$ROOT_DIR/assets/icon_64.png"  "$PKG_DIR/ICON.PNG"
cp "$ROOT_DIR/assets/icon_256.png" "$PKG_DIR/ICON_256.PNG"
cp "$ROOT_DIR/assets/icon_64.png"  "$PKG_DIR/app/ui/images/icon_64.png"
cp "$ROOT_DIR/assets/icon_128.png" "$PKG_DIR/app/ui/images/icon_128.png"
cp "$ROOT_DIR/assets/icon_256.png" "$PKG_DIR/app/ui/images/icon_256.png"

# Copy UI config & lifecycle scripts
cp "$ROOT_DIR/fpk/ui/config"        "$PKG_DIR/app/ui/config"
cp "$ROOT_DIR/fpk/config/privilege" "$PKG_DIR/config/privilege"
cp "$ROOT_DIR/fpk/config/resource"  "$PKG_DIR/config/resource"
cp "$ROOT_DIR/fpk/cmd/main"         "$PKG_DIR/cmd/main"
chmod +x "$PKG_DIR/cmd/main"

for hook in install_init install_callback uninstall_init uninstall_callback upgrade_init upgrade_callback config_init config_callback; do
  printf '#!/bin/bash\nexit 0\n' > "$PKG_DIR/cmd/${hook}"
  chmod +x "$PKG_DIR/cmd/${hook}"
done

# Strip any CRLF
find "$PKG_DIR/cmd" "$PKG_DIR/config" "$PKG_DIR/app/ui" "$PKG_DIR/manifest" -type f -exec sed -i 's/\r$//' {} +

echo "-> Building agy-panel-${VERSION}-${OUT_SUFFIX}.fpk..."
(cd "$BUILD_DIR" && "$FNPACK_BIN" build --directory ./agy_panel)
mv "$BUILD_DIR/agy_panel.fpk" "$DIST_DIR/agy-panel-${VERSION}-${OUT_SUFFIX}.fpk"
echo "✅ Built: $DIST_DIR/agy-panel-${VERSION}-${OUT_SUFFIX}.fpk"
