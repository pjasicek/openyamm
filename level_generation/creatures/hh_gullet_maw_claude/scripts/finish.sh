#!/usr/bin/env bash
# One heavy slot: export.py (Blender, under the lease) then runtime.sh for one model.  finish.sh maw|ganglion
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
m="$1"
token="$(python3 -c "import json;print(json.load(open('$here/creature_3d_progress.json'))['lease_token'])")"
case "$m" in
  maw) args="work/maw_uv.blend Maw Maw_Rig maw GlowOn GlowOff DeadThroat" ;;
  ganglion) args="work/ganglion_uv.blend Ganglion Ganglion_Rig ganglion KnotLive KnotDead DeadKnot" ;;
esac
rm -f "$here/work/${m}_raw.glb"
for attempt in $(seq 1 40); do   # the workspace lock is busy while another job of this project runs
  out="$(cd "$repo" && "$repo/tools/run_creature_blender.sh" --token "$token" level_generation/creatures/hh_gullet_maw_claude/scripts/export.py $args 2>&1)"
  log="$(echo "$out" | sed -n 's/^Blender log: //p' | tail -1)"
  [[ -n "$log" && -f "$log" ]] && grep -E "^OUT|Error|Traceback" "$log" | tail -8
  [[ -f "$here/work/${m}_raw.glb" ]] && break
  echo "export attempt $attempt failed: $(echo "$out" | tail -2)"; sleep 20
done
[[ -f "$here/work/${m}_raw.glb" ]] || { echo "EXPORT FAILED"; exit 1; }
"$here/scripts/runtime.sh" "$m"
