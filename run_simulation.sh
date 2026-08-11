#!/usr/bin/env bash
# Run a single simulation scenario.
# Examples:
#   ./run_simulation.sh aodv
#   ./run_simulation.sh olsr --security=1 --blackhole=1
#   ./run_simulation.sh broadcast --units=50 --time=60
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$ROOT/scripts/platform.sh"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
SIM="${1:-aodv}"
shift || true

mkdir -p "$RESULTS_DIR"
cp "$ROOT/scratch/aman-emergency-network.cc" "$NS3_DIR/scratch/aman-emergency-network.cc"
cp "$ROOT/scratch/aman-emergency-broadcast.cc" "$NS3_DIR/scratch/aman-emergency-broadcast.cc"

find_binary() {
  find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-$1" -perm +111 2>/dev/null | head -1
}

if [[ "$SIM" == "broadcast" ]]; then
  TARGET="aman-emergency-broadcast"
  EXTRA=(--time=120 --units=100 "$@")
else
  TARGET="aman-emergency-network"
  EXTRA=(--routing="$SIM" --time=300 "$@")
fi

BINARY="$(find_binary "$TARGET")"
if [[ -z "$BINARY" ]]; then
  echo "Building $TARGET..."
  (cd "$NS3_DIR/build" && cmake --build . -j"$(parallel_jobs)")
  BINARY="$(find_binary "$TARGET")"
fi

echo "Running $TARGET: $BINARY ${EXTRA[*]}"
(cd "$NS3_DIR" && "$BINARY" "${EXTRA[@]}")

shopt -s nullglob
for f in "$NS3_DIR"/aman-flow-*.xml "$NS3_DIR"/aman-anim-*.xml; do
  mv -f "$f" "$RESULTS_DIR/"
done

echo "[Done] Results moved to $RESULTS_DIR"
