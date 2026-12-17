#!/usr/bin/env bash
# Re-key only the falling and resting poses after the far LOD ladder.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
G="$here/../../claude_shared/gltf_venv/bin/python"
t1=$(mktemp --suffix=.glb)
t2=$(mktemp --suffix=.glb)
trap 'rm -f "$t1" "$t2"' EXIT
log=$(python3 "$here/../../rise_of_baa/scripts/corpse_fix.py" apply "$1" "$t1" "$here/corpse_fix_keys.json")
echo "$log"
if [[ "$log" == *"already carries the keys"* ]]; then
    cp "$1" "$2"
    exit 0
fi
HALF_CLIPS=Death,Dead "$G" "$here/half_keys.py" "$t1" "$t2"
TABARD_CLIPS=Death,Dead "$G" "$here/tabard_keys.py" "$t2" "$2" "$here/../work/tabard_keys_corpse.json"
