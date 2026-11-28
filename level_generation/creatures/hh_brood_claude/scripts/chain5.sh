#!/usr/bin/env bash
# H-61 / H-62 rebuild (2026-11-25), inside ONE hive slot, no new paint: paint.py (new C/D/Mother ramps, same maps) ->
# runtime build (yellow-green emission, D/Mother deep-crack mask) -> far LODs (lod_repair, run k7b_brood_h61) ->
# enlarged egg sac (make_sac_attachment.py) -> sac death keys onto the chosen far-LOD body -> export/hh_brood.glb;
# egg cluster: maps (new glow colour in eggs/props.json) -> export -> egg actor -> LODs -> far LODs.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
R=/home/pjasicek/github/OpenYAMM
LR=$R/level_generation/creatures/lod_repair_claude
RUN=${LOD_RUN:-k7b_brood_h61}
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
cd "$P"
if [ "${SKIP_BROOD:-0}" != 1 ]; then
if [ "${FROM_LODS:-0}" != 1 ]; then
python3 scripts/paint.py brood_paint_v1 | grep -E "footprint|PAINT_DONE"
scripts/build_runtime.sh 2>&1 | tail -4
fi
LOD_REPAIR_PYTHON=$LR/venv/bin/python LOD_REPAIR_RUN=$RUN $LR/venv/bin/python $LR/scripts/repair.py --world hesper \
  --source work/body_detailed.glb hh_brood > work/lod_repair.log 2>&1; tail -2 work/lod_repair.log
step=$(grep -oP 'RESULT hh_brood \K\S+(?= accepted)' work/lod_repair.log)
python3 scripts/make_sac_attachment.py
python3 scripts/sac_death_keys.py $LR/work/$RUN/hh_brood/$step.glb export/hh_brood_eggsac.glb export/hh_brood.glb
python3 scripts/sac_check.py export/hh_brood.glb export/hh_brood_eggsac.glb --json work/sac_check.json | tail -1
fi
if [ "${SKIP_EGGS:-0}" != 1 ]; then
cd "$P/eggs"
scripts/finish_inslot.sh hh_egg_cluster --from maps
W=work/hh_egg_cluster_actor; mkdir -p $W
"${B[@]}" --python scripts/build_egg_actor.py > $W/build.log 2>&1; grep -E "EGG_ACTOR|Error|Trace" $W/build.log
python3 $R/tools/prepare_actor_glb.py $W/hh_egg_cluster_actor_raw.glb $W/lod0.glb
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/lod0.glb $W/intact_lods.glb --mesh-node PodMesh > $W/lods.log 2>&1
"${B[@]}" --python $R/tools/build_actor_lods.py -- $W/intact_lods.glb $W/both_lods.glb --mesh-node HuskMesh >> $W/lods.log 2>&1
python3 $R/tools/model_hide_collapsed_meshes.py $W/both_lods.glb --write $W/both_lods.glb
$LR/venv/bin/python scripts/egg_lods.py $W/both_lods.glb export/hh_egg_cluster_actor.glb > $W/egg_lods.log 2>&1; tail -3 $W/egg_lods.log
fi
echo CHAIN5_DONE
