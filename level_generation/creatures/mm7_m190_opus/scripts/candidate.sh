#!/usr/bin/env bash
# Cooks export/mm7_m190.glb into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing; the axe stays the installed one.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m190_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp $P/export/mm7_m190.glb $C/source/$M/; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m190.glb 2>&1 | tail -1
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f -name '*.glb' -o -name '*.yml' | xargs ls -la | cut -c24-
