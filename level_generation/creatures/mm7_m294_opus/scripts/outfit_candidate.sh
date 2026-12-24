#!/usr/bin/env bash
# The torn costume for the game, nothing installed: the installed shape (all levels) with the new maps of LOD0 and LOD1 -> work/outfit/cand/cooked. LOD2-3 keep their old maps until the far maps are made.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; W=$P/work/outfit; C=$W/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp $P/work/before_reduce/export_mm7_m294.glb $C/source/$M/mm7_m294.glb; python3 -B $P/scripts/new_maps.py $C/source/$M/mm7_m294.glb $W/lod0.glb
$P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m294.glb 2>&1 | tail -2
cp $R/assets_dev/$M/actors.yml $C/cooked/$M/actors.yml
