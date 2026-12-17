#!/usr/bin/env bash
# Untextured clips from a blend (quick.sh) and the motion audit against MM9 -> review/motion_try/<tag>.txt
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
mkdir -p "$here/review/motion_try"
bash "$here/scripts/quick.sh" "$1" "$2" > "$here/review/motion_try/$2.txt" 2>&1
"$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/motion_audit.py "$here/work/${2}_clips.glb" --out "$here/review/motion_try" > /dev/null 2>&1
python3 "$here/scripts/motion_cmp.py" "$here/review/motion_try/${2}_clips.json" "$here/review/motion/mm9_gezzampt.json" >> "$here/review/motion_try/$2.txt"
