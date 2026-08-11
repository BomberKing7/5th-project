#!/usr/bin/env bash
# One command to prepare everything for your presentation PDF.
#
# Usage:
#   ./prepare_presentation.sh          # full pipeline (uses existing results if present)
#   QUICK=1 ./prepare_presentation.sh  # skip long simulations, export assets only
#   FULL=1  ./prepare_presentation.sh  # force full 300s simulation run first
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
PRESENTATION_DIR="${PRESENTATION_DIR:-$ROOT/presentation}"
SIM_TIME="${SIM_TIME:-300}"
BROADCAST_TIME="${BROADCAST_TIME:-120}"
ANIM_DURATION="${ANIM_DURATION:-30}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

export MPLCONFIGDIR="${MPLCONFIGDIR:-$ROOT/.matplotlib}"
mkdir -p "$MPLCONFIGDIR" "$RESULTS_DIR"

echo "=============================================="
echo "  PREPARE PRESENTATION — Emergency Network"
echo "=============================================="
echo ""

# Python deps
if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "==> Creating Python virtual environment..."
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/pip" install -r "$ROOT/requirements.txt"
fi

# Simulations
if [[ "${FULL:-0}" == "1" ]]; then
  echo "==> Running FULL simulations (${SIM_TIME}s each)..."
  SIM_TIME="$SIM_TIME" BROADCAST_TIME="$BROADCAST_TIME" "$ROOT/run_scenarios.sh"
elif [[ "${QUICK:-0}" == "1" ]]; then
  echo "==> QUICK mode — skipping simulations, using existing results/"
  if [[ ! -f "$RESULTS_DIR/aman-flow-aodv.xml" ]]; then
    echo "No results found. Run without QUICK=1 first, or use FULL=1."
    exit 1
  fi
else
  if [[ -f "$RESULTS_DIR/aman-flow-aodv.xml" ]]; then
    echo "==> Results exist — refreshing charts/analysis only"
    echo "    (Set FULL=1 to re-run all simulations)"
    "$PYTHON" "$ROOT/scripts/analyze_results.py" --results-dir "$RESULTS_DIR" --time "$SIM_TIME" --broadcast-time "$BROADCAST_TIME"
    "$PYTHON" "$ROOT/scripts/plot_results.py" --results-dir "$RESULTS_DIR" --time "$SIM_TIME" --broadcast-time "$BROADCAST_TIME" --no-show
  else
    echo "==> No results yet — running simulations..."
    SIM_TIME="$SIM_TIME" BROADCAST_TIME="$BROADCAST_TIME" "$ROOT/run_scenarios.sh"
  fi
fi

echo ""
echo "==> Exporting presentation package..."
"$PYTHON" "$ROOT/scripts/export_presentation.py" \
  --results-dir "$RESULTS_DIR" \
  --output-dir "$PRESENTATION_DIR" \
  --time "$SIM_TIME" \
  --broadcast-time "$BROADCAST_TIME" \
  --anim-duration "$ANIM_DURATION"

echo ""
echo "=============================================="
echo "  READY FOR PRESENTATION"
echo "=============================================="
echo ""
echo "  Open this first:"
echo "    $PRESENTATION_DIR/INDEX.txt"
echo ""
echo "  Slide outline:"
echo "    $PRESENTATION_DIR/docs/presentation_outline.md"
echo ""
echo "  Charts & GIFs for PDF:"
echo "    $PRESENTATION_DIR/assets/"
echo ""
echo "  Live demo commands:"
echo "    $PRESENTATION_DIR/docs/demo_commands.md"
echo ""
