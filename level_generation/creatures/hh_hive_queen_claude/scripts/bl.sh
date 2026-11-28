#!/usr/bin/env bash
# Run one project Blender script in a Hesper heavy slot (16 GB) under the workspace lease; print the log's tail.
#   scripts/bl.sh <script.py> [args...]
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
token="$(python3 -c "import json;print(json.load(open('$here/creature_3d_progress.json'))['lease_token'])")"
script="level_generation/creatures/hh_hive_queen_claude/scripts/$1"; shift
out="$("$repo/level_generation/projects/hesper_hive/tools/slot.sh" 16 "$repo/tools/run_creature_blender.sh" --token "$token" "$script" "$@" 2>&1)"
rc=$?
echo "$out" | tail -3
log="$(echo "$out" | sed -n 's/^Blender log: //p' | tail -1)"
[[ -n "$log" ]] && grep -E "^(OUT|WARN|ERR)|Error|Traceback|error:" "$log" | grep -v "^Read prefs" | tail -${TAIL:-60}
exit $rc
