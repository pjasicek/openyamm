#!/usr/bin/env bash
# Pose-aware step -> runtime candidate, the creature project's LOD route on the new LOD0:
# swap_mp (index buffers into the installed LOD0, every vertex attribute exact) -> build_lods.py (tools/build_actor_lods.py
# 0.5/0.18/0.06, 4 influences, sole/top/corpse-contact points protected) -> the creature's shrink_shadow_lods.py ->
# carry_variants.py -> far LOD repair (lodrepair/, the creature's copy of the LOD playbook ladder, --source this file,
# LOD_REPAIR_RUN=<tag>: lodrepair/work/<tag>/<stem>/) -> verify_far_only -> same_clips (clips, skin, nodes, materials,
# images = installed) -> check_winding.
# Usage: TOK=<lease> [MODEL=xeen_orc NODE=Orc] build_mp.sh <mp npz under work/, e.g. mp_b_r60> [out glb]
set -euo pipefail
tag=$1; cd "$(dirname "$0")/.."; R=/home/pjasicek/github/OpenYAMM
MODEL=${MODEL:-xeen_orc}; NODE=${NODE:-Orc}; export MP_NODE=$NODE REA_NODE=$NODE
G="/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python -W ignore"
BL="flock ../xeen_orc_reduce_claude/work/blender.lock scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
o=work/b_$tag; OUT=${2:-export/${MODEL}_$tag.glb}; mkdir -p "$(dirname $OUT)"
$G scripts/swap_mp.py work/before/$MODEL.glb work/$tag.npz ${o}_lod0.glb
$BL --disable-autoexec --python scripts/build_lods.py -- "$PWD/${o}_lod0.glb" "$PWD/${o}_lods.glb" > ${o}_lods.log 2>&1 </dev/null
grep -E "LOD triangles|PROTECTED|Error" ${o}_lods.log
$G scripts/shrink_shadow_lods.py ${o}_lods.glb ${o}_sf.glb | tail -1 | cut -c1-200
$G scripts/carry_variants.py ${o}_sf.glb
(cd lodrepair && TOK=$TOK LOD_REPAIR_RUN=$tag LOD_REPAIR_PYTHON=$R/level_generation/creatures/lod_repair_claude/venv/bin/python \
  ../scripts/cap.sh python3 scripts/repair.py --source ../${o}_sf.glb $MODEL | tail -3)
chosen=$(python3 -c "import json;print(json.load(open('lodrepair/work/$tag/$MODEL/result.json'))['chosen'])")
echo "FAR chosen $chosen"
cp lodrepair/work/$tag/$MODEL/$chosen.glb $OUT
$R/level_generation/creatures/lod_repair_claude/venv/bin/python lodrepair/scripts/verify_far_only.py ${o}_sf.glb $OUT | tail -1
$G scripts/same_clips.py work/before/$MODEL.glb $OUT
python3 "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" $OUT | tail -1
$G scripts/glb_info.py $OUT | grep -E "NODE|openyamm" | cut -c1-160
