#!/usr/bin/env bash
# The last runtime steps (after build_runtime.sh wrote work/imp_tiers.glb): winding fix, the corpse fix
# (corpse_fix.sh), winding check, bone audit.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
repo=/home/pjasicek/github/OpenYAMM
CS=$repo/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
"$G" "$n/scripts/fix_winding.py" "$n/work/imp_tiers.glb" "$n/work/imp_wound.glb" 2>&1 | grep -v "Unexpected value" | tail -1 | cut -c1-120
# audit lane F2 (2026-12-12): the corpse face down, as Maestro's (scripts/corpse_fix.sh)
bash "$n/scripts/corpse_fix.sh" "$n/work/imp_wound.glb" "$n/export/rob_imp.glb"
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$n/export/rob_imp.glb" 2>&1 | tail -1
python3 "$CS/bone_length_audit.py" "$n/export/rob_imp.glb" | tail -2 | cut -c1-160
ls -la "$n/export/rob_imp.glb"
