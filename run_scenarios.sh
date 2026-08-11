#!/usr/bin/env bash
# Run all Aman simulation scenarios (AODV + OLSR + broadcast), then analyze + plot.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
# shellcheck disable=SC1091
source "$ROOT/scripts/platform.sh"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
SIM_TIME="${SIM_TIME:-300}"
BROADCAST_TIME="${BROADCAST_TIME:-120}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

if [[ ! -d "$NS3_DIR" ]]; then
  echo "NS-3 not found at $NS3_DIR"
  echo "Run ./setup_ns3.sh first."
  exit 1
fi

mkdir -p "$RESULTS_DIR"

cp "$ROOT/scratch/aman-emergency-network.cc" "$NS3_DIR/scratch/aman-emergency-network.cc"
cp "$ROOT/scratch/aman-emergency-broadcast.cc" "$NS3_DIR/scratch/aman-emergency-broadcast.cc"

find_binary() {
  find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-$1" -perm +111 2>/dev/null | head -1
}

build_if_missing() {
  local target="$1"
  local binary
  binary="$(find_binary "$target")"
  if [[ -z "$binary" ]]; then
    echo "==> Building simulations..."
    (cd "$NS3_DIR/build" && cmake --build . -j"$(parallel_jobs)")
    binary="$(find_binary "$target")"
  fi
  echo "$binary"
}

MAIN_BIN="$(build_if_missing "aman-emergency-network")"
BROADCAST_BIN="$(build_if_missing "aman-emergency-broadcast")"

if [[ -z "$MAIN_BIN" ]]; then
  echo "Could not find aman-emergency-network binary."
  exit 1
fi

echo "Using main binary:     $MAIN_BIN"
echo "Using broadcast binary: ${BROADCAST_BIN:-not built}"

collect_outputs() {
  shopt -s nullglob
  for f in "$NS3_DIR"/aman-flow-*.xml "$NS3_DIR"/aman-anim-*.xml; do
    mv -f "$f" "$RESULTS_DIR/"
  done
  for f in "$ROOT"/aman-flow-*.xml "$ROOT"/aman-anim-*.xml; do
    mv -f "$f" "$RESULTS_DIR/" 2>/dev/null || true
  done
}

run_main() {
  local name="$1"
  local routing="$2"
  shift 2
  echo ""
  echo "==========================================="
  echo "  Running: $name  (time=${SIM_TIME}s)"
  echo "==========================================="
  (cd "$NS3_DIR" && "$MAIN_BIN" --routing="$routing" --time="${SIM_TIME}" "$@")
  collect_outputs
}

run_main "AODV baseline" aodv
run_main "AODV + Security" aodv --security=1
run_main "AODV + Blackhole" aodv --blackhole=1
run_main "AODV + Security + Blackhole" aodv --security=1 --blackhole=1

run_main "OLSR baseline" olsr
run_main "OLSR + Security" olsr --security=1
run_main "OLSR + Blackhole" olsr --blackhole=1
run_main "OLSR + Security + Blackhole" olsr --security=1 --blackhole=1

if [[ -n "$BROADCAST_BIN" ]]; then
  echo ""
  echo "==========================================="
  echo "  Running: Emergency Broadcast  (time=${BROADCAST_TIME}s)"
  echo "==========================================="
  (cd "$NS3_DIR" && "$BROADCAST_BIN" --time="${BROADCAST_TIME}" --units=100)
  collect_outputs
fi

echo ""
echo "==> Analyzing results..."
"$PYTHON" "$ROOT/scripts/analyze_results.py" --results-dir "$RESULTS_DIR" --time "$SIM_TIME" --broadcast-time "$BROADCAST_TIME"

echo "==> Plotting charts..."
export MPLCONFIGDIR="${MPLCONFIGDIR:-$ROOT/.matplotlib}"
mkdir -p "$MPLCONFIGDIR"
"$PYTHON" "$ROOT/scripts/plot_results.py" \
  --results-dir "$RESULTS_DIR" \
  --time "$SIM_TIME" \
  --broadcast-time "$BROADCAST_TIME" \
  --output "$RESULTS_DIR/simulation_analysis.png" \
  --no-show

LATEX_FIGURES="${LATEX_FIGURES:-$ROOT/latex/figures}"
mkdir -p "$LATEX_FIGURES"
echo ""
echo "==> Updating LaTeX figures..."
shopt -s nullglob
copied=0
for f in "$RESULTS_DIR"/0*.png "$RESULTS_DIR"/07_dashboard_summary.png "$RESULTS_DIR"/simulation_analysis.png; do
  cp -f "$f" "$LATEX_FIGURES/"
  echo "    $(basename "$f") -> latex/figures/"
  copied=$((copied + 1))
done
if [[ "$copied" -eq 0 ]]; then
  echo "    [warn] No chart PNGs found in $RESULTS_DIR"
else
  echo "    $copied image(s) copied — recompile main.tex on Overleaf"
fi

echo ""
echo "[Done] Results in: $RESULTS_DIR"
echo "[Done] LaTeX figures in: $LATEX_FIGURES"
ls -la "$RESULTS_DIR"
