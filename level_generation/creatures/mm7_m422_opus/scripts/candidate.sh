#!/usr/bin/env bash
# Cooks export/mm7_m422.glb into work/cand/cooked with the proposed bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m422_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp $P/export/mm7_m422.glb $C/source/$M/; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m422.glb 2>&1 | tail -1
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; { diff $R/assets_dev/$M/actors.yml $C/actors_new.yml  || true; } | grep -c '^>'; find $C/cooked -type f
