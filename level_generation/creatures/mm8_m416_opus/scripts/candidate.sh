#!/usr/bin/env bash
# Cooks the body and the carried things into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; C=$P/work/cand; M=worlds/mm8/models; mkdir -p $C/source/$M $C/cooked/$M
cp $P/export/mm8_m416.glb $P/work/export/mm8_m416_crossbow.glb $P/work/export/mm8_m416_bolt.glb $P/work/export/mm8_m416_quiver.glb $C/source/$M/
for f in mm8_m416 mm8_m416_crossbow mm8_m416_bolt mm8_m416_quiver; do $R/level_generation/creatures/opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/cooked/$M/actors.yml
