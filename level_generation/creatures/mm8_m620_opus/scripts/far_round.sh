#!/usr/bin/env bash
# far_round.sh: new LOD2 and LOD3 only (shape, own textures, turned copies) from work/lod0.glb -> export/mm8_m620.glb. LOD0, LOD1 and the clips stay as they are in work/lod0.glb and work/lod_installed.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m620_opus; O=$R/level_generation/creatures/opus_wave; W=$P/work/lod; export TMPDIR=$P/work/tmp
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $W/lods.glb 2>&1 | grep -E "^LOD|Error"
python3 -B $P/scripts/lod_variants.py $W/lods.glb; bash $P/scripts/far.sh | grep -E "^LOD|BAKED|rror"
find_() { $O/heavy3.sh 3 timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $W/baked.glb find $1 2>&1 | grep FIND; }
find_ LOD2 & a=$!; find_ LOD3 & b=$!; OPENBLAS_NUM_THREADS=1 python3 -B $P/scripts/gap_faces.py $W/baked.glb $W/baked.glb LOD2,LOD3 $P/work/tmp $W/lods.glb | grep -E "==|SHOULDER" | cut -c1-200; wait $a; wait $b
python3 -B $P/scripts/far_cover.py $W/baked.glb $P/work/lod_installed/baked.glb; python3 -B $P/scripts/cover.py -- $W/baked.glb $P/export/mm8_m620.glb
python3 -B $O/check_glb.py $P/export/mm8_m620.glb | grep -v Shadow
OPENBLAS_NUM_THREADS=1 python3 -B $P/scripts/gap_faces.py $P/export/mm8_m620.glb $P/export/mm8_m620.glb LOD2,LOD3 $P/work/tmp/ $W/lods.glb | grep -E "==|SHOULDER" | cut -c1-400
