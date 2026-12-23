#!/usr/bin/env bash
# Cooks export/*.glb into work/cand/cooked with both sets of proposed bindings (mm7 and the Rise of Baa layer), for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m442_opus; C=$P/work/cand; M=worlds/mm7/models; B=engine/layers/rise_of_baa; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M $C/cooked/$B $C/bind
for m in mm7_m442 mm7_m442_sickle; do cp $P/export/$m.glb $C/source/$M/$m.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/bind/actors_mm7.yml; cp --remove-destination $C/bind/actors_mm7.yml $C/cooked/$M/actors.yml
python3 $P/scripts/bind.py $R/assets_dev/$B/actors.yml $C/bind/actors_rise_of_baa.yml; cp --remove-destination $C/bind/actors_rise_of_baa.yml $C/cooked/$B/actors.yml; find $C/cooked -type f | wc -l
