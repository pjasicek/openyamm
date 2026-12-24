#!/usr/bin/env bash
# Maps -> LOD0 GLB -> three colour tiers -> glowing eyes -> tier preview textures. build.sh [nomaps]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; C=$R/level_generation/creatures/claude_shared; export OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp
$P/py prep.py | tail -1
[[ ${1:-} == nomaps ]] || $P/py compose.py > $P/work/logs/compose.log 2>&1 || { tail -5 $P/work/logs/compose.log; exit 1; }
$P/py export.py $P/work/lod0_base.glb | tail -1
$P/py verify_glb.py $P/work/lod0_base.glb
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0_tiers.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/emission.py $P/work/lod0_tiers.glb $P/work/lod0.glb --material NecromancerHead --mask $P/work/maps/eye_glow.png --color ${GLOW:-0.80,0.74,1.0} --strength ${STRENGTH:-0.35} | tail -2
python3 -B $C/tier_textures.py $P/work/maps/m294_basecolor.png $P/work/maps/m294_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m294 0 > /dev/null
