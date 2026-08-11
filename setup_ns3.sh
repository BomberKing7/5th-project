#!/usr/bin/env bash
# Download and build NS-3, then install the Aman scratch simulation.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
NS3_VERSION="${NS3_VERSION:-3.41}"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"

# macOS prefers hw.logicalcpu over hw.ncpu
JOBS="${JOBS:-$(sysctl -n hw.logicalcpu 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)}"

echo "==> Project root: $ROOT"
echo "==> NS-3 target:  $NS3_DIR (v$NS3_VERSION)"

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Missing required tool: $1"
    exit 1
  }
}

need_cmd git
need_cmd python3
need_cmd cmake

if ! command -v clang++ >/dev/null 2>&1 && ! command -v g++ >/dev/null 2>&1; then
  echo "Missing required C++ compiler (clang++ or g++)"
  exit 1
fi

if [[ ! -d "$NS3_DIR/.git" ]]; then
  echo "==> Cloning ns-3-dev (release ns-$NS3_VERSION)..."
  rm -rf "$NS3_DIR"
  git clone --depth 1 --branch "ns-$NS3_VERSION" \
    https://gitlab.com/nsnam/ns-3-dev.git "$NS3_DIR" \
    || git clone --depth 1 --branch "ns-$NS3_VERSION" \
      https://github.com/nsnam/ns-3-dev.git "$NS3_DIR"
else
  echo "==> NS-3 already present at $NS3_DIR"
fi

echo "==> Installing scratch simulation..."
mkdir -p "$NS3_DIR/scratch"
cp "$ROOT/scratch/aman-emergency-network.cc" "$NS3_DIR/scratch/aman-emergency-network.cc"

cd "$NS3_DIR"

echo "==> Configuring NS-3 with CMake..."
cmake -B build \
  -DCMAKE_BUILD_TYPE=Release \
  -DNS3_EXAMPLES=OFF \
  -DNS3_TESTS=OFF \
  -DNS3_WARNINGS_AS_ERRORS=OFF \
  -DCMAKE_CXX_FLAGS="-Wno-vla-cxx-extension -Wno-error"

echo "==> Building NS-3 (jobs=$JOBS)..."
cmake --build build -j "$JOBS"
