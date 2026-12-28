#!/usr/bin/env bash
# cand.sh: ready/ -> work/cand (cook, actor rows) and the game pictures of STOP B. Arguments: runs of game.py, default "day" "dungeon".
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; R=/home/pjasicek/github/OpenYAMM; M=worlds/mm7/models; W="bash $P/../opus_wave/leadf_heavy.sh mm7_m430"
mkdir -p "$P/work/cand/source/$M" "$P/work/cand/cooked/$M"
for f in mm7_m430 mm7_m430_dagger_astra; do cp --remove-destination "$P/ready/$f.glb" "$P/work/cand/source/$M/$f.glb"; LOCAL=1 $W 8 python3 -B "$R/tools/cook_models.py" --profile desktop --source "$P/work/cand/source" --output "$P/work/cand/cooked" --only "$M/$f.glb"; done
python3 -B "$P/scripts/bind.py"; bash "$P/scripts/private_game.sh"
if [ $# = 0 ]; then set -- day dungeon; fi
for r in "$@"; do LOCAL=1 $W 6 python3 -B "$P/claude/game.py" $r; done
