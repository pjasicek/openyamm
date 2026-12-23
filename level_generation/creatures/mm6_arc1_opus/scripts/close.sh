#!/usr/bin/env bash
# Open back faces of work/lod/baked.glb get turned copies -> export/mm6_arc1.glb, then check_glb.py and the cooked candidate.
# KEEP=1: only textures changed, the open faces found last time are still right.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; O=$R/level_generation/creatures/opus_wave; export TMPDIR=$P/work/tmp; mkdir -p $P/export; j=()
find_() { for i in 1 2 3; do $O/on_server.sh timeout 1700 blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND && return; done; $O/heavy3.sh 3 timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND; }
[[ ${KEEP:-} ]] || for l in LOD0 LOD1 LOD2 LOD3; do find_ $l & j+=($!); done; for x in ${j[@]+"${j[@]}"}; do wait $x; done
python3 -B $P/scripts/cover.py -- $P/work/lod/baked.glb $P/export/mm6_arc1.glb; python3 -B $O/check_glb.py $P/export/mm6_arc1.glb | grep -v Shadow
bash $P/scripts/candidate.sh
