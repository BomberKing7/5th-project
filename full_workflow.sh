#!/usr/bin/env bash
# Workflow script to build, run all scenarios, and analyze
# Useful for testing your changes end-to-end
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "=========================================="
echo "  NS-3 Simulation Build & Run Workflow"
echo "=========================================="

# Build
echo ""
echo "1/4 Building simulations..."
"$ROOT/build.sh" || exit 1

# Run all scenarios
echo ""
echo "2/4 Running scenarios..."

scenarios=(
  "aodv"
  "aodv --security=1"
  "aodv --blackhole=1"
  "aodv --security=1 --blackhole=1"
  "olsr"
  "olsr --security=1"
  "olsr --blackhole=1"
  "olsr --security=1 --blackhole=1"
  "broadcast"
)

for scenario in "${scenarios[@]}"; do
  "$ROOT/run_scenario.sh" $scenario || true
  echo ""
done

# Analyze
echo "3/4 Analyzing results..."
"$ROOT/analyze.sh" || true

echo ""
echo "✓ Complete! Check results in: $ROOT/results/"
