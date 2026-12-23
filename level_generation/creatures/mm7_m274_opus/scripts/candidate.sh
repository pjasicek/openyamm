#!/usr/bin/env bash
# Cooks export/*.glb into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m274_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for m in mm7_m274 mm7_m274_staff_opus; do cp $P/export/$m.glb $C/source/$M/$m.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
if grep -q mm7_m274_staff_opus $R/assets_dev/$M/actors.yml; then cp --remove-destination $R/assets_dev/$M/actors.yml $C/actors_new.yml; else python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; fi      # bound already since the install
 cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
