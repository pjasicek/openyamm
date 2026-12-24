#!/usr/bin/env bash
# Cooks export/*.glb into work/cand/cooked with the proposed bindings (bind.py), for ingame.py --cand. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m226_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for m in mm7_m226 mm7_m226_sword_opus; do cp $P/export/$m.glb $C/source/$M/$m.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml $P/actors_rows_proposed.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
