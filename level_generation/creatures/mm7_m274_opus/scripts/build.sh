#!/usr/bin/env bash
# build.sh [merge|compose] : paint -> maps -> LOD0 with tiers (work/lod0.glb). From the merge or the compose step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6
[[ ${1:-merge} == merge ]] && { $PY $S/merge.py Head > $D/work/logs/merge_Head.log & $PY $S/merge.py Body > $D/work/logs/merge_Body.log; wait; cat $D/work/logs/merge_Head.log $D/work/logs/merge_Body.log; }
$PY $S/crown.py; $PY $S/compose.py | tee $D/work/logs/compose.log
$PY $S/export.py $D/work/maps $D/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
for s in 0:m274 1:m274_head; do python3 -B $C/tier_textures.py $D/work/maps/${s#*:}_basecolor.png $D/work/maps/${s#*:}_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_${s#*:} ${s%%:*} | tail -1; done
