#!/usr/bin/env bash
# cand_rounds.sh "<run> <options>" ...: cook the candidate, prove that the cooked GLB is newer than the export, only then the game rounds
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; G=$P/work/cand/cooked/worlds/mm8/models/mm8_m628.glb
bash $P/scripts/candidate.sh > $P/work/tmp/cand2.txt 2>&1
[[ $G -nt $P/export/mm8_m628.glb ]] || { echo "cooked GLB older than the export"; exit 1; }
echo "cooked $(date -r $G +%H:%M:%S), export $(date -r $P/export/mm8_m628.glb +%H:%M:%S)"; bash $P/scripts/game_round.sh "$@"
