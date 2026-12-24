#!/usr/bin/env bash
# The final outfit, LOD0: installed tunic, sleeves and head, untorn net stockings, laced boots, pentagram. outfit_final.sh [nopaint] -> work/outfit/final/lod0.glb; maps work/outfit/final/maps. Needs work/maps (build.sh) and work/outfit/own_*.npz (own_paint.py with OUTFIT=1).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; C=$R/level_generation/creatures/claude_shared; W=$P/work/outfit/final; export OUTFIT=1 STOCKINGS=whole OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp; mkdir -p $W/painted $W/maps
if [[ ${1:-} != nopaint ]]; then MAPS_OUT=work/outfit/final/painted $P/py compose.py Body > $W/body.log 2>&1 & a=$!; MAPS_OUT=work/outfit/final/painted $P/py compose.py Head > $W/head.log 2>&1 || { tail -5 $W/head.log; exit 1; }; wait $a || { tail -5 $W/body.log; exit 1; }; fi
$P/py outfit_mix.py work/outfit/final/painted work/outfit/final/maps | tee $W/mix.log
$P/py export.py $W/lod0_base.glb outfit/final/maps | tail -1; $P/py verify_glb.py $W/lod0_base.glb | grep -v "error mm 0.0" || true
python3 -B $C/region_variants.py $W/lod0_base.glb $W/lod0_tiers.glb $W/maps/ramps.json | tail -1
python3 -B $C/emission.py $W/lod0_tiers.glb $W/lod0.glb --material NecromancerHead --mask $W/maps/eye_glow.png --color 0.80,0.74,1.0 --strength 0.35 | tail -1
