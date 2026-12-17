#!/usr/bin/env bash
# leg_ik.py on a clip of work/post_try.glb, then the floor contact (clip_lows) and pelvis range.
# Usage: ik_try.sh <clip> <tag> [leg_ik options]   Log: review/motion_try/ik_<tag>.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
c="$1"; t="$2"; shift 2
L="$here/review/motion_try/ik_$t.txt"
"$G" "$here/scripts/leg_ik.py" "$here/work/post_try.glb" "$here/work/ik_$t.glb" "$c" \
  /home/pjasicek/github/OpenYAMM/assets_source/worlds/mm9/models/mm9_gezzampt.glb "$@" 2>&1 | grep -v Unexpected > "$L"
python3 "$here/scripts/clip_lows.py" "$here/work/ik_$t.glb" "$c" >> "$L" 2>&1
python3 "$here/scripts/floor_check.py" "$here/work/ik_$t.glb" 60 2>&1 | grep " $c " >> "$L"
