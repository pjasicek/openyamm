#!/usr/bin/env bash
# build.sh [maps]: (compose ->) LOD0 -> tiers -> LOD1 and shadows (shared builder) -> LOD2, LOD3 (far.py) -> export/mm7_m190.glb
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m190_opus; C=$P/../claude_shared; W=$P/../opus_wave; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; mkdir -p $P/work/lod $P/export; L=$P/work/logs
[[ ${1:-} != maps ]] || (builtin cd $P && python3 -B scripts/compose.py) > $L/compose.log
[[ ${1:-} == far ]] || { $C/gltf_venv/bin/python -W ignore $P/scripts/export.py | tail -1
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -1
$W/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node M190 > $L/lods.log 2>&1 || { tail -5 $L/lods.log; exit 1; }; grep "LOD tri" $L/lods.log || true
python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; }
$W/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/far.py $P/work/lod/lods.glb $P/export/mm7_m190.glb > $L/far.log 2>&1 || { tail -8 $L/far.log; exit 1; }; cut -c1-1500 $L/far.log
