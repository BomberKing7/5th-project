#!/usr/bin/env bash
# Clone and build NetAnim — the official NS-3 network animation viewer.
# Your friend likely used this to play the .xml animation files.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
NETANIM_DIR="${NETANIM_DIR:-$ROOT/netanim}"

echo "==> NetAnim setup"

# Check for Qt
if ! command -v qmake >/dev/null 2>&1 && ! command -v qmake-qt5 >/dev/null 2>&1 && ! command -v qmake-qt6 >/dev/null 2>&1; then
  echo "Qt not found. Install it first:"
  echo "  brew install qt"
  echo ""
  echo "Then re-run: ./setup_netanim.sh"
  exit 1
fi

if [[ ! -d "$NETANIM_DIR/.git" ]]; then
  echo "==> Cloning NetAnim..."
  git clone --depth 1 https://gitlab.com/nsnam/netanim.git "$NETANIM_DIR" \
    || git clone --depth 1 https://github.com/nsnam/netanim.git "$NETANIM_DIR"
fi

cd "$NETANIM_DIR"

# Build using CMake (newer versions) or qmake (older)
if [[ -f "CMakeLists.txt" ]]; then
  echo "==> Building with CMake..."
  mkdir -p build
  cd build
  cmake .. -DCMAKE_BUILD_TYPE=Release
  make -j"$(sysctl -n hw.ncpu 2>/dev/null || echo 4)"
  cd ..
elif [[ -f "NetAnim.pro" ]]; then
  echo "==> Building with qmake..."
  QMAKE="$(command -v qmake 2>/dev/null || command -v qmake-qt6 2>/dev/null || command -v qmake-qt5 2>/dev/null)"
  make clean 2>/dev/null || true
  "$QMAKE" NetAnim.pro
  make -j"$(sysctl -n hw.ncpu 2>/dev/null || echo 4)"
else
  echo "Error: Neither CMakeLists.txt nor NetAnim.pro found"
  exit 1
fi

NETANIM_BIN=""
if [[ -f "$NETANIM_DIR/build/NetAnim" ]]; then
  NETANIM_BIN="$NETANIM_DIR/build/NetAnim"
elif [[ -f "$NETANIM_DIR/NetAnim" ]]; then
  NETANIM_BIN="$NETANIM_DIR/NetAnim"
else
  echo "Warning: NetAnim binary not found"
  exit 1
fi

echo ""
echo "[OK] NetAnim built: $NETANIM_BIN"
echo ""
echo "To view your simulation animation:"
echo "  $NETANIM_BIN results/aman-anim-aodv.xml"
echo ""
echo "Or use this alias for convenience:"
echo "  alias netanim='$NETANIM_BIN'"
