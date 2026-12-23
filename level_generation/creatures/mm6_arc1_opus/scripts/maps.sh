#!/usr/bin/env bash
# Maps -> LOD0 GLB -> three colour tiers -> tier preview textures. Everything reads the frozen UVs and the merged paint.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; C=$R/level_generation/creatures/claude_shared; PY=$C/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp
[[ ${1:-} == nomaps ]] || python3 -B $P/scripts/compose.py ${1:-} | tee $P/work/logs/compose.log
$PY -W ignore $P/scripts/export.py $P/work/maps $P/work/lod0_base.glb 2>/dev/null | tail -1
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $P/work/maps/arc1_basecolor.png $P/work/maps/arc1_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier 0 > /dev/null
