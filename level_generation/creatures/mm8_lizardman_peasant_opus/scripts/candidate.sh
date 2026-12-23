#!/usr/bin/env bash
# Cooks export/mm8_lizardman_peasant.glb into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$(dirname "$(dirname "$(readlink -f "$0")")"); export TMPDIR=$P/work/tmp; C=$P/work/cand; mkdir -p $C/source/worlds/mm8/models $C/cooked/worlds/mm8/models
cp $P/export/mm8_lizardman_peasant.glb $C/source/worlds/mm8/models/
$P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only worlds/mm8/models/mm8_lizardman_peasant.glb 2>&1 | tail -3
python3 $P/scripts/bind.py $R/assets_dev/worlds/mm8/models/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/worlds/mm8/models/actors.yml
