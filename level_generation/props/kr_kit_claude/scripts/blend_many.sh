#!/usr/bin/env bash
# Run several Blender scripts (no arguments) one after another inside ONE lane-P heavy slot.
# Usage: scripts/blend_many.sh scripts/build_a.py scripts/build_b.py ...
cd "$(dirname "$0")/.."
exec scripts/vp_slot.sh 16 bash -c '
for s in "$@"; do
  /snap/bin/blender -b --factory-startup --python-exit-code 1 --python "$s" 2>&1 | grep -E "GEOMETRY|GLOW|CHEST|HANDCAR|ARM_PARTS|EXPORTED|Error|Traceback|line [0-9]+" ; echo "BLEND_DONE $s"
done' blend_many "$@"
