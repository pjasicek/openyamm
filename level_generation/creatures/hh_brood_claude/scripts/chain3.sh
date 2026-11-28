#!/usr/bin/env bash
# Inside ONE hive slot: Brood clips -> skeleton (no AO) -> runtime build -> clip sheets -> far LODs;
# egg cluster finish -> egg actor -> LODs -> far LODs.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
R=/home/pjasicek/github/OpenYAMM
O=$R/output/hesper_hive/K7b/brood
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
LR=$R/level_generation/creatures/lod_repair_claude
cd "$P"
if [ "${SKIP_BROOD:-0}" != 1 ]; then
"${B[@]}" --python scripts/anim.py > work/anim.log 2>&1; grep -E "CLIP|ANIM_DONE|Error|Trace" work/anim.log | cut -c1-260
"${B[@]}" --python scripts/export_skeleton.py -- --no-ao > work/export.log 2>&1; grep -E "EXPORT_DONE|Error|Trace" work/export.log
scripts/build_runtime.sh 2>&1 | tail -6
"${B[@]}" --python scripts/clip_sheet.py -- work/anim.blend $O/clips_q2.png q Standing,Walking,Running,Attack,Spit,Hit,Death,Fidget 6 > work/sheet.log 2>&1
"${B[@]}" --python scripts/clip_sheet.py -- work/anim.blend $O/clips_side2.png side Attack,Spit,Hit,Death 6 >> work/sheet.log 2>&1
python3 scripts/compose_sheet.py $O/clips_q2.png_tiles; python3 scripts/compose_sheet.py $O/clips_side2.png_tiles
LOD_REPAIR_PYTHON=$LR/venv/bin/python LOD_REPAIR_RUN=k7b_brood $LR/venv/bin/python $LR/scripts/repair.py --world hesper \
  --source work/body_detailed.glb hh_brood > work/lod_repair.log 2>&1; tail -3 work/lod_repair.log
fi
if [ "${SKIP_EGGS:-0}" != 1 ]; then
cd "$P/eggs"
scripts/finish_inslot.sh hh_egg_cluster
W=work/hh_egg_cluster_actor; mkdir -p $W
"${B[@]}" --python scripts/build_egg_actor.py > $W/build.log 2>&1; grep -E "EGG_ACTOR|Error|Trace" $W/build.log
python3 $R/tools/prepare_actor_glb.py $W/hh_egg_cluster_actor_raw.glb $W/lod0.glb
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/lod0.glb $W/intact_lods.glb --mesh-node PodMesh > $W/lods.log 2>&1
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/intact_lods.glb $W/both_lods.glb --mesh-node HuskMesh >> $W/lods.log 2>&1
python3 $R/tools/model_hide_collapsed_meshes.py $W/both_lods.glb --write $W/both_lods.glb
$LR/venv/bin/python scripts/egg_lods.py $W/both_lods.glb export/hh_egg_cluster_actor.glb > $W/egg_lods.log 2>&1; tail -3 $W/egg_lods.log
fi
echo CHAIN3_DONE
