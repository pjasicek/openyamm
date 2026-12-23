#!/usr/bin/env bash
# build.sh [merge|compose] : paint -> maps -> LOD0 with tiers (work/lod0.glb)
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6
[[ ${1:-merge} == merge ]] && { $PY $S/merge_paint.py Head > $D/work/logs/merge_Head.log & $PY $S/merge_paint.py Body > $D/work/logs/merge_Body.log; wait; cat $D/work/logs/merge_Head.log $D/work/logs/merge_Body.log; }
$PY $S/compose.py | tee $D/work/logs/compose.log
$PY $S/export.py $D/work/lod0_base.glb $D/work/maps | tail -3
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $D/work/maps/m428_basecolor.png $D/work/maps/m428_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_m428 0 | tail -1
