#!/usr/bin/env bash
# head_round.sh [from: hi|bake|paint|maps] <out.png>: source -> bake -> paint -> maps and LOD0 GLB -> heads beside the old one. new_head.py and uv.py come before it.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; f=$1; set -eo pipefail; cd $P
[[ $f == hi ]] && { $V -B scripts/head_hi.py; f=bake; }
[[ $f == bake ]] && { CAP=16 bash scripts/bl.sh "head_bake.py" -- "bake.py Head ao" | grep -E "^==|rror"; f=paint; }
[[ $f == paint ]] && { $V -B scripts/head_paint.py; f=maps; }
[[ $f == glb ]] && HEAD=nomaps; bash scripts/maps.sh ${HEAD-head} | grep -E "face grade|opening|iris|Face|Hair|Strand|rror|WROTE"
bash scripts/bl.sh "headcmp.py $2 old=work/before_install/assets_source/worlds/mm6/models/mm6_arc1.glb installed=work/stateB4/export/mm6_arc1.glb candidate=work/lod0.glb:a res=640 size=.34 az=0,40,90,180" | grep -E "^==|rror|HEAD "
