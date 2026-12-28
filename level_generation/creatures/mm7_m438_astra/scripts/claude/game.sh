#!/usr/bin/env bash
# game.sh [run ...]: the painted near model in a private, isolated game (day, dungeon, fight, look), near level forced. LOCAL=1 through leadf_heavy.sh.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra; R=/home/pjasicek/github/OpenYAMM; C=$P/work/cand; M=worlds/mm7/models; mkdir -p $C/source/$M $C/cooked/$M
for f in mm7_m438 mm7_m438_forearm_astra; do cp --remove-destination $C/painted/$f.glb $C/source/$M/$f.glb; python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb | tail -1; done
[ -f $C/cooked/$M/actors.yml ] || python3 -B $P/scripts/claude/bind_private.py
bash $P/scripts/private_game.sh
for r in "${@:-day dungeon}"; do case $r in fight) x=--fight ;; look) x=--look ;; *) x='' ;; esac; python3 -B $P/scripts/claude/ingame.py $P $r --review claude/stopE --world mm7 --ids 427,428,429 ${LOD---lod 0} $x; done
