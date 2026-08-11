#!/usr/bin/env bash
# Generate a visual network animation (GIF/MP4) from the NS-3 simulation.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
NS3_DIR="${NS3_DIR:-$ROOT/ns-3}"
RESULTS_DIR="${RESULTS_DIR:-$ROOT/results}"
SIM_TIME="${SIM_TIME:-60}"
ROUTING="${ROUTING:-aodv}"
SECURITY="${SECURITY:-0}"
BLACKHOLE="${BLACKHOLE:-0}"
FPS="${FPS:-8}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

mkdir -p "$RESULTS_DIR"
export MPLCONFIGDIR="${MPLCONFIGDIR:-$ROOT/.matplotlib}"
mkdir -p "$MPLCONFIGDIR"

# Build binary if needed
cp "$ROOT/scratch/aman-emergency-network.cc" "$NS3_DIR/scratch/aman-emergency-network.cc"
BINARY="$(find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-aman-emergency-network" -perm +111 2>/dev/null | head -1)"
if [[ -z "$BINARY" ]]; then
  (cd "$NS3_DIR/build" && cmake --build . --target scratch_aman-emergency-network -j4)
  BINARY="$(find "$NS3_DIR/build/scratch" -maxdepth 1 -name "ns3.*-aman-emergency-network" -perm +111 | head -1)"
fi

ARGS=(--routing="$ROUTING" --time="$SIM_TIME")
[[ "$SECURITY" == "1" ]] && ARGS+=(--security=1)
[[ "$BLACKHOLE" == "1" ]] && ARGS+=(--blackhole=1)

SUFFIX="$ROUTING"
[[ "$SECURITY" == "1" ]] && SUFFIX="${SUFFIX}-secure"
[[ "$BLACKHOLE" == "1" ]] && SUFFIX="${SUFFIX}-blackhole"

ANIM_FILE="$RESULTS_DIR/aman-anim-${SUFFIX}.xml"
VIDEO_GIF="$RESULTS_DIR/network_animation_${SUFFIX}.gif"
VIDEO_MP4="$RESULTS_DIR/network_animation_${SUFFIX}.mp4"

echo "==> Running simulation for animation (${SIM_TIME}s)..."
(cd "$NS3_DIR" && "$BINARY" "${ARGS[@]}")

shopt -s nullglob
for f in "$NS3_DIR"/aman-anim-*.xml; do
  mv -f "$f" "$RESULTS_DIR/"
done

if [[ ! -f "$ANIM_FILE" ]]; then
  echo "Animation file not found: $ANIM_FILE"
  exit 1
fi

echo "==> Creating video from $ANIM_FILE ..."
if command -v ffmpeg >/dev/null 2>&1; then
  "$PYTHON" "$ROOT/scripts/netanim_to_video.py" "$ANIM_FILE" -o "$VIDEO_MP4" --fps "$FPS" --duration "$SIM_TIME"
  echo ""
  echo "[Done] MP4 video: $VIDEO_MP4"
else
  "$PYTHON" "$ROOT/scripts/netanim_to_video.py" "$ANIM_FILE" -o "$VIDEO_GIF" --fps "$FPS" --duration "$SIM_TIME"
  echo ""
  echo "[Done] GIF animation: $VIDEO_GIF"
  echo ""
  echo "Tip: install ffmpeg for MP4 output:"
  echo "  brew install ffmpeg"
fi

echo ""
echo "Interactive viewer (what your friend likely used):"
echo "  ./setup_netanim.sh          # one-time install"
echo "  ./netanim/NetAnim $ANIM_FILE"
