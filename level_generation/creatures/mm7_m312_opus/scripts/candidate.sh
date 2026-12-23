#!/usr/bin/env bash
# Cooks export/mm7_m312.glb into work/cand/cooked with both sets of proposed bindings (mm7 and the Rise of Baa layer), for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m312_opus; C=$P/work/cand; M=worlds/mm7/models; B=engine/layers/rise_of_baa; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M $C/bind
cp $P/export/mm7_m312.glb $C/source/$M/mm7_m312.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m312.glb 2>&1 | tail -1
# since the install of 2026-12-23 the live rows carry the bindings: take the live files as they are (bind.py was for the first install)
mkdir -p $C/cooked/$B; cp --remove-destination $R/assets_dev/$M/actors.yml $C/cooked/$M/actors.yml; cp --remove-destination $R/assets_dev/$B/actors.yml $C/cooked/$B/actors.yml; find $C/cooked -type f
