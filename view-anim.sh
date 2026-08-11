#!/usr/bin/env bash
# View NetAnim animation files from this project
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
NETANIM_BIN="$ROOT/netanim/build/NetAnim"

if [[ ! -f "$NETANIM_BIN" ]]; then
  echo "NetAnim not built. Run: ./setup_netanim.sh"
  exit 1
fi

# If no arguments, show usage
if [[ $# -eq 0 ]]; then
  echo "Usage: ./view-anim.sh <xml_file>"
  echo ""
  echo "Available animations:"
  ls -1 "$ROOT/results"/*.xml 2>/dev/null | xargs -n1 basename || echo "(no results yet)"
  echo ""
  echo "Examples:"
  echo "  ./view-anim.sh results/aman-anim-aodv.xml"
  echo "  ./view-anim.sh results/aman-anim-aodv-secure.xml"
  exit 1
fi

# Open NetAnim - manual file selection
if [[ $# -gt 0 ]]; then
  FILE="$1"
  if [[ ! "$FILE" = /* ]]; then
    FILE="$ROOT/$FILE"
  fi
  
  if [[ ! -f "$FILE" ]]; then
    echo "Error: File not found: $FILE"
    exit 1
  fi
  
  echo "Opening NetAnim..."
  echo ""
  echo "📂 File path copied to clipboard:"
  echo "$FILE"
  echo "$FILE" | pbcopy
  echo ""
  echo "In NetAnim: File → Open → Cmd+V (paste)"
  
  # Start NetAnim
  "$NETANIM_BIN" &
else
  "$NETANIM_BIN" &
fi
