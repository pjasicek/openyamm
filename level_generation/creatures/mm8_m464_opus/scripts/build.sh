#!/usr/bin/env bash
# Maps -> LOD0 GLB -> three colour tiers -> tier preview textures. build.sh [nomaps]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus; C=$R/level_generation/creatures/claude_shared; export OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp
$P/py prep.py
[[ ${1:-} == nomaps ]] || $P/py compose.py > $P/work/logs/compose.log 2>&1 || { tail -5 $P/work/logs/compose.log; exit 1; }
$P/py export.py $P/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $P/work/maps/m464_basecolor.png $P/work/maps/m464_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m464 0 > /dev/null
python3 -B $C/tier_textures.py $P/work/maps/m464_head_basecolor.png $P/work/maps/m464_head_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m464_head 1 > /dev/null
