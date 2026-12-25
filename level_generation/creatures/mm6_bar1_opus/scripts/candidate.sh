#!/usr/bin/env bash
# Cooks export/ into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project (user, 24 December: nothing of this character goes into assets_dev).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_bar1_opus; C=$P/work/cand; M=worlds/mm6/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination $P/export/mm6_bar1_opus.glb $C/source/$M/mm6_bar1.glb; cp --remove-destination $P/export/mm6_bar1_sword_opus.glb $C/source/$M/mm6_bar1_sword_opus.glb
for f in mm6_bar1 mm6_bar1_sword_opus; do $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
