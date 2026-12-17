#!/usr/bin/env bash
# Crossbowman (lane L6b): the left support hand's 16-panel sheet in the crossbow's frame (xb_tiller_views.py: from
# the prod end, from below, from the far side, from the near side) at four moments of the holding clips.
# Usage: xb_grip_l_sheet.sh <review glb> <out png> <token>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
GLB=$1; OUT=$2; TOK=$3
RAW=$(dirname "$OUT")/raw_l
mkdir -p "$RAW"
MOM="Standing:1.233 Walking:0.6 Attack:0.567 Hit:0.333"
mapfile -t specs < <(python3 "$P/scripts/xb_tiller_views.py" "$GLB" 0.16 $MOM)
"$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$TOK" \
  level_generation/creatures/rob_crossbowman_claude/scripts/xb_pose_render.py "$GLB" "$RAW/l" 420 "${specs[@]}" \
  | grep -E "Traceback|Error" || true
cells=()
for m in $MOM; do
  c=${m%%:*}; t=$(printf '%.3f' "${m#*:}")
  for v in xsec below far near; do cells+=("$c $t $v=$RAW/l_${c}_${t}_T_$v.png"); done
done
python3 "$P/scripts/xb_sheet.py" "$OUT" 400 4 "${cells[@]}"
