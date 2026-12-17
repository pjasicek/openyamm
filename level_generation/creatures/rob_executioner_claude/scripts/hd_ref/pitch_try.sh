#!/usr/bin/env bash
# Try a head-butt pitch set on the untextured clips (work/q1_clips0.glb) and measure AttackMelee against MM9.
# Usage: scripts/pitch_try.sh <tag> <half width> <bone=deg> ...   -> review/motion_try/<tag>.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
t="$1"; shift
mkdir -p "$here/review/motion_try"
"$G" "$here/scripts/head_pitch.py" "$here/work/q1_clips0.glb" "$here/work/try_$t.glb" AttackMelee "$@" > "$here/review/motion_try/$t.txt" 2>&1
"$G" "$here/scripts/half_keys.py" "$here/work/try_$t.glb" "$here/work/try_${t}_h.glb" >> "$here/review/motion_try/$t.txt" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/motion_audit.py "$here/work/try_${t}_h.glb" --out "$here/review/motion_try" > /dev/null 2>&1
python3 "$here/scripts/motion_cmp.py" "$here/review/motion_try/try_${t}_h.json" "$here/review/motion/mm9_gezzampt.json" | grep "AttackMelee \|Standing" >> "$here/review/motion_try/$t.txt"
python3 "$here/scripts/motion_detail.py" "$here/review/motion_try/try_${t}_h.json" "$here/review/motion/mm9_gezzampt.json" AttackMelee | tail -2 >> "$here/review/motion_try/$t.txt"
