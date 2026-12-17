#!/usr/bin/env bash
# Clips, tail keys and floor on an existing bind GLB. Usage: clips_only.sh <rev> [bind glb]
set -euo pipefail
R=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
BIND=${2:-$n/work/rig_${R}_bind.glb}
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
F=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor/floor_fix.py
"$G" "$n/scripts/clips_imp.py" "$BIND" "$n/work/rig_${R}_clips.glb" "$n/roles_$R.json" "$n/work/clips_$R.json" 2>&1 | grep -v "Unexpected value" | cut -c1-400
"$G" "$n/scripts/tail_keys.py" "$n/work/rig_${R}_clips.glb" "$n/work/rig_${R}_tail.glb" "$n/tail_keys_$R.json" 2>&1 | grep -v "Unexpected value" | tail -1 | cut -c1-400
H=$(python3 "$n/scripts/hover_amount.py" "$n/work/rig_${R}_tail.glb"); echo "HOVER $H"
python3 "$F" "$n/work/rig_${R}_tail.glb" "$n/work/rig_${R}_floor0.glb" --hover "$H" Death Dead --ground-death Death Dead 2>&1 | tail -2
python3 "$F" "$n/work/rig_${R}_floor0.glb" "$n/work/rig_${R}_floor.glb" --raise Death2 2>&1 | tail -2
