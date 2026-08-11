#!/usr/bin/env bash
# Run individual scenarios
# Usage: ./run_scenario.sh <scenario_name> [extra_args...]
# Examples:
#   ./run_scenario.sh aodv
#   ./run_scenario.sh aodv --security=1
#   ./run_scenario.sh olsr --blackhole=1
#   ./run_scenario.sh broadcast

set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
SIM_TIME="${SIM_TIME:-300}"
BROADCAST_TIME="${BROADCAST_TIME:-120}"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <routing|broadcast> [--security=1] [--blackhole=1] [--time=N]"
  echo ""
  echo "Examples:"
  echo "  $0 aodv"
  echo "  $0 aodv --security=1"
  echo "  $0 aodv --blackhole=1 --security=1"
  echo "  $0 olsr"
  echo "  $0 broadcast"
  echo "  $0 aodv --time=600"
  exit 1
fi

mkdir -p "$RESULTS_DIR"

# Copy latest scratch files
cp "$ROOT/scratch/aman-emergency-network.cc" "$NS3_DIR/scratch/aman-emergency-network.cc"
cp "$ROOT/scratch/aman-emergency-broadcast.cc" "$NS3_DIR/scratch/aman-emergency-broadcast.cc"

find_binary() {
  find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-$1" -perm +111 2>/dev/null | head -1
}

SCENARIO="$1"
shift || true

# Delete old animation files for this scenario to force fresh generation
rm -f "$RESULTS_DIR"/aman-anim-"$SCENARIO"*.xml "$NS3_DIR"/aman-anim-"$SCENARIO"*.xml

case "$SCENARIO" in
  broadcast)
    BIN="$(find_binary "aman-emergency-broadcast")"
    if [[ -z "$BIN" ]]; then
      echo "Error: aman-emergency-broadcast binary not found. Run ./build.sh first."
      exit 1
    fi
    echo "Running Emergency Broadcast (${BROADCAST_TIME}s)..."
    (cd "$NS3_DIR" && "$BIN" --time="${BROADCAST_TIME}" --units=100 "$@")
    ;;
  
  aodv|olsr)
    BIN="$(find_binary "aman-emergency-network")"
    if [[ -z "$BIN" ]]; then
      echo "Error: aman-emergency-network binary not found. Run ./build.sh first."
      exit 1
    fi
    echo "Running $SCENARIO (${SIM_TIME}s)..."
    (cd "$NS3_DIR" && "$BIN" --routing="$SCENARIO" --time="${SIM_TIME}" "$@")
    ;;
  
  *)
    echo "Error: Unknown scenario '$SCENARIO'"
    echo "Valid options: aodv, olsr, broadcast"
    exit 1
    ;;
esac

# Move output files
echo "Collecting output files..."
shopt -s nullglob
for f in "$NS3_DIR"/aman-flow-*.xml "$NS3_DIR"/aman-anim-*.xml; do
  mv -f "$f" "$RESULTS_DIR/"
done
for f in "$ROOT"/aman-flow-*.xml "$ROOT"/aman-anim-*.xml; do
  mv -f "$f" "$RESULTS_DIR/" 2>/dev/null || true
done

echo "✓ Results saved to: $RESULTS_DIR"
ls -lh "$RESULTS_DIR"/aman-*.xml 2>/dev/null | tail -5
