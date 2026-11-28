#!/usr/bin/env bash
# Inside ONE Hesper slot (slot.sh 16 scripts/actor.sh): both props exported -> the sac actor (two bones, scale swap)
# -> LOD1 + shadows for each state -> hide collapsed meshes -> far LODs per visible state -> export/hh_queen_eggsac_actor.glb
set -u
P="$(cd "$(dirname "$0")/.." && pwd)"
R="$(cd "$P/../../../.." && pwd)"
LR=$R/level_generation/creatures/lod_repair_claude
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
cd "$P"
W=work/hh_queen_eggsac_actor; mkdir -p $W
"${B[@]}" --python scripts/build_egg_actor.py > $W/build.log 2>&1; grep -E "EGG_ACTOR|Error|Trace" $W/build.log
python3 $R/tools/prepare_actor_glb.py $W/hh_queen_eggsac_actor_raw.glb $W/lod0.glb
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/lod0.glb $W/intact_lods.glb --mesh-node PodMesh > $W/lods.log 2>&1
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/intact_lods.glb $W/both_lods.glb --mesh-node HuskMesh >> $W/lods.log 2>&1
python3 $R/tools/model_hide_collapsed_meshes.py $W/both_lods.glb --write $W/both_lods.glb
$LR/venv/bin/python scripts/egg_lods.py $W/both_lods.glb export/hh_queen_eggsac_actor.glb > $W/egg_lods.log 2>&1; tail -3 $W/egg_lods.log
echo ACTOR_DONE
