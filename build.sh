#!/usr/bin/env bash
# Build NS-3 simulations
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$ROOT/scripts/platform.sh"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"

if [[ ! -d "$NS3_DIR" ]]; then
  echo "NS-3 not found at $NS3_DIR"
  echo "Run ./setup_ns3.sh first."
  exit 1
fi

echo "==> Building simulations..."
(cd "$NS3_DIR/build" && cmake --build . -j"$(sysctl -n hw.ncpu 2>/dev/null || echo 4)")

echo "==> Build complete!"
echo ""
echo "Available binaries:"
find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-aman-*" -perm +111 2>/dev/null | sort
