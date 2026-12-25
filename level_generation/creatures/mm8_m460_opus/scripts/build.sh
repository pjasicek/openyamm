#!/usr/bin/env bash
# build.sh [merge|compose] : paint -> maps -> LOD0 with hair tiers and glowing eyes (work/lod0.glb), staff with its tiers and far levels (export/mm8_m460_staff_opus.glb). From the merge or the compose step on. Run through heavy3.sh 10.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=6; P=$(dirname "$(dirname "$(realpath "$0")")"); S=$P/scripts; C=$P/../claude_shared; PY="$C/gltf_venv/bin/python -W ignore"; W=$P/work; [[ -e $P/work/tmp/TRIAL ]] && W=$P/work/tmp/trial; L=$P/work/logs; export TMPDIR=$P/work/tmp
[[ ${1:-merge} == merge ]] && { $PY $S/merge.py Head | tee $L/merge_Head.log; $PY $S/merge.py Body | tee $L/merge_Body.log; }
$PY $S/compose.py | tee $L/compose.log
$PY $S/export.py $W/maps $W/lod0_base.glb | tail -1
python3 -B $C/region_variants.py $W/lod0_base.glb $W/lod0_tiers.glb $W/maps/ramps.json | tail -2
G=$(python3 -c "import json; t=json.load(open('$S/tune.json'))['eye']; print(*t['glow'], sep=','); print(t['strength'])"); python3 -B $C/emission.py $W/lod0_tiers.glb $W/lod0.glb --material M460Head --mask $W/maps/m460_head_glow.png --color "$(head -1 <<< "$G")" --strength "$(tail -1 <<< "$G")"
python3 -B $C/tier_textures.py $W/maps/m460_head_basecolor.png $W/maps/m460_head_region_mask.png $W/maps/ramps.json $W/maps/tier_m460_head | tail -1
$PY $S/staff_glb.py | tail -1; $PY $S/staff_lods.py; $PY $S/staff_glb.py $W/staff_lods.npz | tail -1
E=$P/export; [[ $W == */trial ]] && E=$W; $PY $S/reduce/staff_far.py $E/mm8_m460_staff_opus.glb $W/staff_far.glb; mv $W/staff_far.glb $E/mm8_m460_staff_opus.glb      # the light far levels, 338 / 191 / 155
python3 -B $C/tier_textures.py $W/maps/m460_staff_basecolor.png $W/maps/m460_staff_region_mask.png $W/maps/staff_ramps.json $W/maps/tier_staff | tail -1
