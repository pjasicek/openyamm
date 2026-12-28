#!/usr/bin/env bash
# Cooks export/mm8_m612.glb (or $1) into work/cand/cooked with the proposed rows of MM8 and MM7, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m612_opus; C=${2:-$P/work/cand}; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M $C/cooked/worlds/mm7/models
cp --remove-destination ${1:-$P/export/mm8_m612.glb} $C/source/$M/mm8_m612.glb; bash $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm8_m612.glb 2>&1 | tail -1
for w in mm8 mm7; do python3 $P/scripts/bind.py $w $R/assets_dev/worlds/$w/models/actors.yml $C/actors_$w.yml; cp --remove-destination $C/actors_$w.yml $C/cooked/worlds/$w/models/actors.yml; done; find $C/cooked -type f
