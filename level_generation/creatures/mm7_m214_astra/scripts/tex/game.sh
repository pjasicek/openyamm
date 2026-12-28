#!/bin/bash
# game.sh: cooks work/cand/mm7_m214.glb for the private copy and takes the STOP B game pictures; run through lane_e.sh local 8
set -eu; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; M=worlds/mm7/models; D=$P/work/cand; export TMPDIR=$P/work/tmp
mkdir -p $D/source/$M $D/cooked/$M; cp --remove-destination $D/mm7_m214.glb $D/source/$M/; python3 -B $P/scripts/cook_models.py --profile desktop --source $D/source --output $D/cooked --only $M/mm7_m214.glb | tail -2; cp --remove-destination $P/work/actors.yml $D/cooked/$M/
bash $P/scripts/private_game.sh; G="$P/../claude_shared/gltf_venv/bin/python $P/scripts/tex/game.py"
for s in ${SPOTS:-day dark}; do $G $s --spot $s; $G ${s}_back --spot $s --turn 180,180,180; [ -n "${NOSPR:-}" ] || { $G ${s}_spr --spot $s --sprites --old; $G ${s}_back_spr --spot $s --turn 180,180,180 --sprites --old; }; done
