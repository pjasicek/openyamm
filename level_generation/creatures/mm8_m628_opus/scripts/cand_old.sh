#!/usr/bin/env bash
# cand_old.sh <glb> <name>: another state of the model cooked into work/cand_<name> (same rows), for ingame.py --cand --cand-dir cand_<name>
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m628_opus; C=$P/work/cand_$2; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M; cp --remove-destination $1 $C/source/$M/mm8_m628.glb
LOCAL=1 $P/../opus_wave/wave_heavy.sh g 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm8_m628.glb" 2>&1 | tail -1; cp --remove-destination $P/work/cand/actors_new.yml $C/cooked/$M/actors.yml; echo "$2 cooked"
