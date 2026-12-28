#!/usr/bin/env bash
# cand.sh [glb]: export (default work/claude/rob_wraith.glb) -> work/cand: cooked for the private game copy, actor rows
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM;P=$R/level_generation/creatures/rob_wraith_opus;W="bash $P/../opus_wave/leadf_heavy.sh rob_wraith";export TMPDIR=$P/work/tmp
mkdir -p $P/work/cand/source/{engine,worlds/mm7}/models $P/work/cand/cooked
cp --remove-destination ${1:-$P/work/claude/rob_wraith.glb} $P/work/cand/source/engine/models/rob_wraith.glb;cp --remove-destination $R/assets_source/engine/models/rob_wraith.cook.yml $P/work/cand/source/engine/models/
LOCAL=1 $W 8 python3 -B $R/tools/cook_models.py --profile desktop --source $P/work/cand/source --output $P/work/cand/cooked --only engine/models/rob_wraith.glb
python3 -B $P/scripts/bind.py;bash $P/scripts/private_game.sh
