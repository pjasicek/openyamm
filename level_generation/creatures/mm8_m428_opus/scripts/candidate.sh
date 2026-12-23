#!/usr/bin/env bash
# Cooks export/mm8_m428.glb and her copy of the dark elf man's new dagger into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m428_opus; C=$P/work/cand; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp $P/export/mm8_m428.glb $C/source/$M/mm8_m428.glb; cp $P/export/mm8_m428_dagger_opus.glb $C/source/$M/
for m in mm8_m428 mm8_m428_dagger_opus; do $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml ${1:-} ${2:-}; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
