#!/usr/bin/env bash
# Cooks the GLBs of ready/ (FROM=<folder>: of that one) into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_mer1_astra; C=$P/work/cand; M=worlds/mm6/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for f in mm6_mer1 mm6_mer1_club_astra; do cp --remove-destination ${FROM:-$P/ready}/$f.glb $C/source/$M/$f.glb; python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$f.glb 2>&1 | tail -1; done
cp --remove-destination $P/work/actors_new.yml $C/cooked/$M/actors.yml
