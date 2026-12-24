#!/usr/bin/env bash
# build.sh [project|merge|compose]: paint -> maps -> LOD0 with tiers (work/lod0.glb), from that step on.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; S=$D/scripts; C=$D/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; F=${1:-merge}; L=$D/work/logs
if [[ $F == project ]]; then for k in "face tail grip" "jerkin trousers cowl plate" "bootl bootr bracerl bracerr" "belt sheath handl handr"; do $PY $S/project.py $k > "$L/project_${k%% *}.log" & done; wait; cat $L/project_{face,jerkin,bootl,belt}.log | grep -v "^$"; F=merge; fi
if [[ $F == merge ]]; then for w in Head Body Sword; do $PY $S/merge.py $w > $L/merge_$w.log & done; wait; cat $L/merge_{Head,Body,Sword}.log; fi
$PY $S/compose.py | tee $L/compose.log
$PY $S/export.py $D/work/maps $D/work/lod0_base.glb | tail -1
$PY $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -2
$PY $C/tier_textures.py $D/work/maps/m226_basecolor.png $D/work/maps/m226_region_mask.png $D/work/maps/ramps.json $D/work/maps/tier_m226 0 | tail -1; ls $D/work/maps
