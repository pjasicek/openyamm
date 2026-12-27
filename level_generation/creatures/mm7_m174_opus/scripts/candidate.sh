#!/usr/bin/env bash
# Cooks export/mm7_m174.glb into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing, writes nothing outside this project.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m174_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination ${BODY:-$P/export/mm7_m174.glb} $C/source/$M/mm7_m174.glb; $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m174.glb 2>&1 | tail -1
A=$R/assets_dev/$M/actors.yml; if grep -q sun_crown $A; then cp --remove-destination $A $C/actors_new.yml; else python3 $P/scripts/bind.py $A $C/actors_new.yml; fi      # installed since 25 December: rows and effect are in already
 cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml
E=engine/effects/authored; mkdir -p $C/cooked/$E; L=$R/assets_dev/$E/library.yml; if grep -q sun_crown $L; then cp --remove-destination $L $C/cooked/$E/library.yml; else python3 -B $P/scripts/add_effect.py $L $C/cooked/$E/library.yml; fi      # the flare of the rays, only in this overlay
find $C/cooked -type f
