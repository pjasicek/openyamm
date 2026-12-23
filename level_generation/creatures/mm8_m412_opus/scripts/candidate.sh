#!/usr/bin/env bash
# Cooks export/mm8_m412.glb into work/cand/cooked with the installed bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; C=$P/work/cand; mkdir -p $C/source/worlds/mm8/models $C/cooked/worlds/mm8/models
cp $P/export/mm8_m412.glb $C/source/worlds/mm8/models/mm8_m412.glb
$R/tools/heavy.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only worlds/mm8/models/mm8_m412.glb 2>&1 | tail -3
cp --remove-destination $R/assets_dev/worlds/mm8/models/actors.yml $C/cooked/worlds/mm8/models/actors.yml   # first install: bind.py <installed> <this copy> instead; find $C/cooked -type f | head -20
