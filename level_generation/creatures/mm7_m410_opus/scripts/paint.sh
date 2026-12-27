#!/usr/bin/env bash
# paint.sh [project|merge|compose] : paint -> maps -> LOD0 with tiers (work/lod0.glb), from that step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; L=$D/work/logs; A=${1:-project}
[[ $A == project ]] && $PY $S/project.py ${SETS:-} > $L/project${SETS:+_part}.log
[[ $A != compose ]] && { for w in Head Body; do $PY $S/merge.py $w > $L/merge_$w.log & done; wait; cat $L/merge_*.log; }
$PY $S/compose.py | tee $L/compose.log
$PY $S/export.py | tail -1
python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
for i in 0 1; do s=$([[ $i == 0 ]] && echo m410 || echo m410_head); python3 -B $C/tier_textures.py $D/work/maps/${s}_basecolor.png $D/work/maps/${s}_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_$s $i | tail -1; done
$PY $S/dagger_paint.py; $PY $S/dagger_glb.py | tail -5
