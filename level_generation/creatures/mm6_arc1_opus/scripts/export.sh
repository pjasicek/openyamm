#!/usr/bin/env bash
# Whole chain after an edit of tune.json or clips.py: maps, LOD0, LOD1-3, colour variants -> export/mm6_arc1.glb. export.sh [nomaps]
# KEEP=1 export.sh: only textures changed, the open faces found last time (work/lod/baked.glb.LOD*.json) are still right: skips the search.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; export TMPDIR=$P/work/tmp; mkdir -p $P/work/lod $P/export
bash $P/scripts/maps.sh "${1:-}"
$R/level_generation/creatures/opus_wave/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb 2>&1 | grep -E "^LOD|Error"
python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; bash $P/scripts/far.sh | grep -E "^LOD|BAKED|rror"; O=$R/level_generation/creatures/opus_wave; j=()
find_() { $O/on_server.sh timeout 1700 blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND || $O/heavy3.sh 3 timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND; }
[[ ${KEEP:-} ]] || for l in LOD0 LOD1 LOD2 LOD3; do find_ $l & j+=($!); done; for x in ${j[@]}; do wait $x; done
python3 -B $P/scripts/cover.py -- $P/work/lod/baked.glb $P/export/mm6_arc1.glb; python3 -B $R/level_generation/creatures/opus_wave/check_glb.py $P/export/mm6_arc1.glb | grep -v Shadow
