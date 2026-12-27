#!/usr/bin/env bash
# Cooks export/mm8_m456_opus.glb and export/mm8_m456_sword_opus.glb into work/cand/cooked with the new bindings, for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
# The model stays out of assets_dev until the user says so (2026-12-24).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m456_opus; C=$P/work/cand; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination ${BODY:-$P/export/mm8_m456_opus.glb} $C/source/$M/mm8_m456.glb; cp --remove-destination $P/export/mm8_m456_sword_opus.glb $C/source/$M/mm8_m456_sword.glb
for m in mm8_m456 mm8_m456_sword; do $P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
