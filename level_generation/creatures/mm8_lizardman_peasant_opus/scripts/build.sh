#!/usr/bin/env bash
# build.sh: maps -> LOD0 GLB -> tiers -> LODs -> export/mm8_lizardman_peasant.glb; needs the projections (project_paint.py) and work/clips.npz
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$(dirname "$(dirname "$(readlink -f "$0")")"); C=$P/../claude_shared; F=$P/../lod_repair_claude; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; mkdir -p $P/work/lod $P/export
[[ ${1:-} == nomaps ]] || { python3 -B $P/scripts/compose.py > $P/work/logs/compose.log; $C/gltf_venv/bin/python -B $P/scripts/patch_head.py; }
$C/gltf_venv/bin/python -W ignore $P/scripts/export.py $P/work/maps $P/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json | tail -2
for s in 0:m400 1:m400_head; do python3 -B $C/tier_textures.py $P/work/maps/${s#*:}_basecolor.png $P/work/maps/${s#*:}_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_${s#*:} ${s%%:*} > /dev/null; done
$P/../opus_wave/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node Lizardman 2>&1 | grep "LOD tri"
python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb
LOD_CURVATURE_WEIGHT=8 LOD_CURVATURE_LEVELS=1,2 $P/../opus_wave/heavy3.sh 8 $F/venv/bin/python -B $P/scripts/build_far.py $P/work/lod/lods.glb $P/work/lod/far.glb
cp $P/work/lod/far.glb $P/export/mm8_lizardman_peasant.glb; ls -la $P/export/mm8_lizardman_peasant.glb
