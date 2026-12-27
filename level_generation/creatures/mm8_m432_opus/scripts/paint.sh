#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# paint.sh [project|merge|compose] : paint -> maps -> LOD0 with tiers (work/lod0.glb), from that step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; L=$D/work/logs; A=${1:-project}
[[ $A == project ]] && $PY $S/project.py > $L/project.log
[[ $A != compose ]] && { $PY $S/merge.py Head > $L/merge_Head.log & $PY $S/merge.py Body > $L/merge_Body.log; wait; cat $L/merge_Head.log $L/merge_Body.log; }
$PY $S/compose.py | tee $L/compose.log
$PY $S/export.py $D/work/maps $D/work/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $D/work/maps/m432_basecolor.png $D/work/maps/m432_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_m432 0 | tail -1
