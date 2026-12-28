#!/usr/bin/env bash
# paint.sh [project|merge|compose]: paint -> maps -> export/mm8_ratman_opus.glb (LOD0, three tiers) and the sword, from that step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; S=$D/scripts/tex; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; L=$D/work/logs; A=${1:-project}; cd $S
[[ $A == project ]] && $PY project.py > $L/project.log
[[ $A != compose ]] && { for w in Head Body Sword; do $PY merge.py $w > $L/merge_$w.log & done; wait; cat $L/merge_*.log; }
$PY compose.py | tee $L/compose.log
$PY export.py $D/work/maps $D/work/lod0_base.glb | grep tris
$PY $C/region_variants.py $D/work/lod0_base.glb $D/export/mm8_ratman_opus.glb $D/work/maps/ramps.json | tail -2
$PY $C/tier_textures.py $D/work/maps/ratman_basecolor.png $D/work/maps/ratman_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_ratman 0 | tail -1
