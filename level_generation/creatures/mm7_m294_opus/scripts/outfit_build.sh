#!/usr/bin/env bash
# The torn costume, LOD0 only, everything in work/outfit/ (never work/maps, never export/). outfit_build.sh [own] [Body|Head ...]: own = paint hair, cape, jewel again first
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; C=$R/level_generation/creatures/claude_shared; W=$P/work/outfit; export OUTFIT=1 OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp; mkdir -p $W/maps $W/logs
S=("$@"); if [[ ${1:-} == own ]]; then S=("${@:2}"); for s in ${S[@]:-Body Head}; do $P/py own_paint.py $s | tail -1; done; fi
$P/py compose.py ${S[@]:-Body Head} > $W/logs/compose.log 2>&1 || { tail -8 $W/logs/compose.log; exit 1; }; grep -E "skin|bare|tears|dye|MAPS" $W/logs/compose.log
$P/py export.py $W/lod0_base.glb outfit/maps | tail -1; $P/py verify_glb.py $W/lod0_base.glb | grep -v "error mm 0.0" || true
python3 -B $C/region_variants.py $W/lod0_base.glb $W/lod0_tiers.glb $W/maps/ramps.json | tail -1
python3 -B $C/emission.py $W/lod0_tiers.glb $W/lod0.glb --material NecromancerHead --mask $W/maps/eye_glow.png --color 0.80,0.74,1.0 --strength 0.35 | tail -1
python3 -B $C/tier_textures.py $W/maps/m294_basecolor.png $W/maps/m294_region_mask.png $W/maps/ramps.json $W/maps/tier_m294 0 > /dev/null
