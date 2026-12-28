#!/usr/bin/env bash
# paint.sh <project|merge|compose> [sets or groups of the first step]: paint -> maps -> tiers -> export/mm7_m628*_opus.glb, from that step on
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; S=$P/scripts; C=$P/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3; L=$P/work/logs; A=${1:-compose}; shift || true
if [[ $A == project ]]; then for s in "$@"; do $PY $S/project.py $s > $L/project_$s.log 2>&1 & [[ $(jobs -r | wc -l) -ge 4 ]] && wait -n; done; wait; grep -h "outline\|seen\|gains\|Error" $L/project_*.log; set --; fi
G=("$@"); [[ ${#G[@]} == 0 ]] && G=(Body Head Bow)
if [[ $A != compose ]]; then for g in "${G[@]}"; do $PY $S/merge.py $g > $L/merge_$g.log 2>&1 & done; wait; for g in "${G[@]}"; do cat $L/merge_$g.log; done; fi
for g in "${G[@]}"; do $PY $S/compose.py $g > $L/compose_$g.log 2>&1 & done; wait; for g in "${G[@]}"; do cat $L/compose_$g.log; done
$PY $S/export.py | tail -1; python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/export/mm8_m628.glb $P/work/maps/ramps.json | tail -2
python3 -B $C/tier_textures.py $P/work/maps/m628_basecolor.png $P/work/maps/m628_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_m628 0 | tail -1
