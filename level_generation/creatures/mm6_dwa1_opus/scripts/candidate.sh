#!/usr/bin/env bash
# Cooks export/mm6_dwa1.glb and the axe into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project (user, 24 December: nothing of this character goes into assets_dev).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_dwa1_opus; C=$P/work/cand; M=worlds/mm6/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for f in mm6_dwa1 mm6_dwa1_axe_opus; do cp --remove-destination $P/export/$f.glb $C/source/$M/$f.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
if grep -q mm6_dwa1_axe_opus $R/assets_dev/$M/actors.yml; then cp --remove-destination $R/assets_dev/$M/actors.yml $C/actors_new.yml; else python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; fi; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml
find $C/cooked -type f
