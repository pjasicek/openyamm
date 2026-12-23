#!/usr/bin/env bash
# Maps -> LOD0 GLB -> tiers -> tier preview textures. Run from the project folder.
set -euo pipefail
export OPENBLAS_NUM_THREADS=4; PY=../claude_shared/gltf_venv/bin/python; C=../claude_shared
$PY -W ignore scripts/after_freeze.py 2>/dev/null
[[ ${1:-} == maps ]] || $PY -W ignore scripts/clips.py 2>/dev/null > work/logs/clips.log &
python3 -B scripts/compose.py > work/logs/compose.log; python3 -B scripts/plug.py >> work/logs/compose.log; wait
$PY -W ignore scripts/export.py work/maps work/lod0_base.glb 2>/dev/null | tail -1
python3 -B $C/region_variants.py work/lod0_base.glb work/lod0.glb work/maps/ramps.json | tail -2
for s in 0:m412 1:m412_head; do python3 -B $C/tier_textures.py work/maps/${s#*:}_basecolor.png work/maps/${s#*:}_region_mask.png work/maps/ramps.json work/maps/tier_${s#*:} ${s%%:*} > /dev/null; done
