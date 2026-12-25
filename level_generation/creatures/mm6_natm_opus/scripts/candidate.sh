#!/usr/bin/env bash
# Cooks the GLBs of work/final/ (FROM=<folder>: of that one) into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_natm_opus; C=$P/work/cand; M=worlds/mm6/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for f in mm6_natm mm6_natm_spear_opus mm6_natm_buckler_opus; do cp --remove-destination ${FROM:-$P/work/final}/$f.glb $C/source/$M/$f.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
