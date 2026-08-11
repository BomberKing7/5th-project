#!/usr/bin/env bash
# Analyze and plot results
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
SIM_TIME="${SIM_TIME:-300}"
BROADCAST_TIME="${BROADCAST_TIME:-120}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

if [[ ! -d "$RESULTS_DIR" ]]; then
  echo "No results directory found at $RESULTS_DIR"
  exit 1
fi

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

echo ""
echo "✓ Analysis complete!"
echo "  Charts: $RESULTS_DIR/simulation_analysis.png"
