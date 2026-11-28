#!/usr/bin/env bash
# Run one Crawler Blender operation under its project lease and the shared memory limit.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
if [[ -z ${CREATURE_3D_TOKEN:-} ]]; then
    read -r CREATURE_3D_TOKEN < "$here/work/.lease_token"
fi
export CREATURE_3D_TOKEN
cd "$repo"
status=0
slot=(level_generation/projects/hesper_hive/tools/slot.sh 16)
[[ -n ${NO_SLOT:-} ]] && slot=()   # already inside a held slot (a chained queue script)
output=$("${slot[@]}" tools/run_creature_blender.sh \
    "level_generation/creatures/hh_crawler_claude/scripts/$1" "${@:2}" 2>&1) || status=$?
log=$(awk '/Blender log/ { print $3 }' <<< "$output")
if [[ -f $log ]]; then
    rg '^[A-Z][A-Z0-9_]+[ :]' "$log" | cut -c1-400 || true
fi
if (( status != 0 )); then
    echo "$output" >&2
    [[ ! -f $log ]] || tail -18 "$log" >&2
fi
exit "$status"
