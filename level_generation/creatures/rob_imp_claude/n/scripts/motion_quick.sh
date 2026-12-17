#!/usr/bin/env bash
# motion_audit on a rig/clip GLB and the comparison with the donor's own clips. Usage: motion_quick.sh <glb> <tag>
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
O=$n/review/motion_$2; mkdir -p "$O"
cp "$1" "$O/$2.glb"
"$C/gltf_venv/bin/python" "$C/motion_audit.py" "$O/$2.glb" --out "$O" > "$O/log.txt" 2>&1
python3 "$n/scripts/motion_cmp.py" "$O/$2.json" "$n/review/motion/donor_roles.json"
