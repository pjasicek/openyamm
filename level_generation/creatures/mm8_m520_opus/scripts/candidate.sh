#!/usr/bin/env bash
# Cooks export/mm8_m520.glb and its boulder into work/cand/cooked with the proposed MM8 rows, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m520_opus; C=$P/work/cand; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for f in mm8_m520 mm8_m520_boulder; do cp --remove-destination $P/export/$f.glb $C/source/$M/$f.glb; bash $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py mm8 $R/assets_dev/worlds/mm8/models/actors.yml $C/actors_mm8.yml; cp --remove-destination $C/actors_mm8.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
