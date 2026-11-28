#!/usr/bin/env bash
# One heavy slot: export.py (Blender, under the lease) then runtime.sh.   finish.sh [anim blend]
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
token="$(python3 -c "import json;print(json.load(open('$here/creature_3d_progress.json'))['lease_token'])")"
touch "$here/work/export.marker"
for attempt in $(seq 1 40); do
  out="$(cd "$repo" && "$repo/tools/run_creature_blender.sh" --token "$token" level_generation/creatures/hh_hive_queen_claude/scripts/export.py "${1:-work/queen_anim.blend}" 2>&1)"
  log="$(echo "$out" | sed -n 's/^Blender log: //p' | tail -1)"
  [[ -n "$log" && -f "$log" ]] && grep -E "^OUT|Error|Traceback" "$log" | tail -8
  [[ "$here/work/queen_raw.glb" -nt "$here/work/export.marker" ]] && break
  echo "export attempt $attempt failed: $(echo "$out" | tail -2)"; sleep 20
done
[[ "$here/work/queen_raw.glb" -nt "$here/work/export.marker" ]] || { echo "EXPORT FAILED"; exit 1; }
"$here/scripts/runtime.sh"
