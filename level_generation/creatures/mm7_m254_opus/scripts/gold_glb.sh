#!/usr/bin/env bash
# gold material test: UVs, textures, GLB with the three candidates as the three skins, cooked into work/cand/cooked with the actor rows that point to it. Nothing goes into assets_dev.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m254_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
[[ ${1:-} == glb ]] || { $P/../claude_shared/xatlas_venv/bin/python -B $P/scripts/gold_uv.py; $P/scripts/run.sh gold_bake.py; }
$P/scripts/run.sh gold_glb.py; cp --remove-destination $P/export/gold_test.glb $C/source/$M/mm7_m254.glb
LOCAL=1 $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m254.glb 2>&1 | tail -2
python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
