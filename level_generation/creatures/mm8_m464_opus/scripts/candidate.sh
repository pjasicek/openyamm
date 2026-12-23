#!/usr/bin/env bash
# Cooks export/mm8_m464.glb into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus; C=$P/work/cand; mkdir -p $C/source/worlds/mm8/models $C/cooked/worlds/mm8/models
cp $P/export/mm8_m464.glb $C/source/worlds/mm8/models/mm8_m464.glb
$R/level_generation/creatures/opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only worlds/mm8/models/mm8_m464.glb 2>&1 | tail -3
python3 -B $P/scripts/bind.py $R/assets_dev/worlds/mm8/models/actors.yml $C/cooked/worlds/mm8/models/actors.yml
