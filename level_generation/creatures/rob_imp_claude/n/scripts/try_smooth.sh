#!/usr/bin/env bash
# Torso weight smoothing trials on the UV'd mesh: v5 = 8 iterations, v6 = 20; motion audit of each against the donor.
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
for spec in v5:8 v6:20; do
  R=${spec%%:*}; it=${spec##*:}
  CLEAN=uv_v2 SPINE=0 SMOOTH=$it bash "$n/scripts/build_rig.sh" "$R" 2>&1 | grep -E "^RIG|STEP|Error" | cut -c1-200
  echo "== $R smooth $it"
  bash "$n/scripts/motion_quick.sh" "$n/work/rig_${R}_floor.glb" "$R" | grep -E "CLIP|WORST"
done
