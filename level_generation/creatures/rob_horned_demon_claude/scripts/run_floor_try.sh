#!/usr/bin/env bash
# Running floor variants on work/hd_tiers.glb -> work/runtry_<tag>.glb, lows in review/motion_try/run_<tag>.txt
# Usage: scripts/run_floor_try.sh <tag> <floor_fix ops for Running...>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
t="$1"; shift
"$G" "$here/../claude_shared/floor/floor_fix.py" "$here/work/hd_tiers.glb" "$here/work/runtry_$t.glb" "$@" 2>&1 | grep -v Unexpected | tail -2 > "$here/review/motion_try/run_$t.txt"
python3 "$here/scripts/clip_lows.py" "$here/work/runtry_$t.glb" Running >> "$here/review/motion_try/run_$t.txt" 2>&1
python3 "$here/scripts/floor_check.py" "$here/work/runtry_$t.glb" 60 2>&1 | grep Running >> "$here/review/motion_try/run_$t.txt"
