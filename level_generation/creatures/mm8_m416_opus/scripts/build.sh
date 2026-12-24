#!/usr/bin/env bash
# maps -> LOD0 GLB -> three colour tiers -> tier preview textures. build.sh [maps]  (maps: compose.py first)
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; C=$R/level_generation/creatures/claude_shared; export OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp
$P/py prep.py
[[ ${1:-} != maps ]] || $P/py compose.py > $P/work/logs/compose.log 2>&1 || { tail -5 $P/work/logs/compose.log; exit 1; }
$P/py export.py $P/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $P/work/maps/m416_basecolor.png $P/work/maps/m416_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m416 0 > /dev/null
python3 -B $C/tier_textures.py $P/work/maps/m416_head_basecolor.png $P/work/maps/m416_head_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m416_head 1 > /dev/null
