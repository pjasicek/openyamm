#!/usr/bin/env bash
# Crossbowman (lane L6b): after a change to C's plates (xb_plates.py): the parts (xb_parts.py), the plates' UVs in
# Blender (xb_parts_blender.py --uv-parts pltop_l,pltop_r, with the tier C bust renders in work/l6b/renders_plates),
# then the review round (xb_round.sh).  Usage: xb_plates_round.sh <lease token>
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
python3 "$P/scripts/xb_parts.py" | grep -E "pltop|PLATES"
"$R/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$1" \
  level_generation/creatures/rob_crossbowman_claude/scripts/xb_parts_blender.py "$P/work/l6b/renders_plates" \
  --tiers c --uv-parts pltop_l,pltop_r | grep -E "Traceback|Error" || true
bash "$P/scripts/xb_round.sh" "$1"
