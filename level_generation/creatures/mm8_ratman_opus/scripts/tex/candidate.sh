#!/usr/bin/env bash
# Cooks export/mm8_ratman_opus.glb and export/mm8_ratman_sword_opus.glb into work/cand/cooked with the proposed rows, for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_ratman_opus; C=$P/work/cand; M=worlds/mm8/models; export TMPDIR=$P/work/tmp LOCAL=1; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination $P/export/mm8_ratman_opus.glb $C/source/$M/mm8_ratman.glb; cp --remove-destination $P/export/mm8_ratman_sword_opus.glb $C/source/$M/mm8_ratman_sword_opus.glb
for m in mm8_ratman mm8_ratman_sword_opus; do $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 $P/scripts/rows_patch.py 1.66 3.05 3.95 0.567 $C/cooked/$M/actors.yml; find $C/cooked -type f | head
