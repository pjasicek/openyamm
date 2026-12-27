#!/usr/bin/env bash
# paint.sh [project|merge|compose] : paint -> maps -> LOD0 with tiers (work/lod0.glb), from that step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; L=$D/work/logs; A=${1:-project}
[[ $A == project ]] && $PY $S/project.py > $L/project.log
[[ $A != compose ]] && { $PY $S/merge.py Head > $L/merge_Head.log & $PY $S/merge.py Body > $L/merge_Body.log; wait; cat $L/merge_Head.log $L/merge_Body.log; }
$PY $S/compose.py | tee $L/compose.log
$PY $S/export.py $D/work/maps $D/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $D/work/maps/m174_basecolor.png $D/work/maps/m174_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_m174 0 | tail -1
