#!/usr/bin/env bash
# Cooks export/mm8_m604.glb (or $1) into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m604_opus; C=$P/work/cand; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination $P/export/mm8_m604.glb $P/export/mm8_m604_sword_opus.glb $C/source/$M/; bash $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm8_m604*.glb" 2>&1 | tail -2
$P/py rows.py; cp --remove-destination $P/work/tmp/actors_new.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
