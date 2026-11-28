#!/usr/bin/env bash
# export.py (Blender, under the lease) then runtime.sh, in one Hesper 16 GB slot:  slot.sh 16 scripts/finish.sh
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
token="$(python3 -c "import json;print(json.load(open('$here/creature_3d_progress.json'))['lease_token'])")"
marker="$here/work/.finish_start"
touch "$marker"
out="$(cd "$repo" && "$repo/tools/run_creature_blender.sh" --token "$token" level_generation/creatures/hh_bile_bloat_claude/scripts/export.py 2>&1)"
log="$(echo "$out" | sed -n 's/^Blender log: //p' | tail -1)"
[[ -n "$log" && -f "$log" ]] && grep -E "^OUT|Error|Traceback" "$log" | tail -8
[[ "$here/work/bloat_raw.glb" -nt "$marker" ]] || { echo "EXPORT FAILED: $(echo "$out" | tail -3)"; exit 1; }
"$here/scripts/runtime.sh"
