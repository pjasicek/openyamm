#!/usr/bin/env bash
# Inside ONE hive slot: Brood clips again -> clay clip sheets -> skeleton export + AO bake.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
O=/home/pjasicek/github/OpenYAMM/output/hesper_hive/K7b/brood
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
cd "$P"
"${B[@]}" --python scripts/anim.py > work/anim.log 2>&1; grep -E "CLIP|ANIM_DONE|Error|Trace" work/anim.log
"${B[@]}" --python scripts/clip_sheet.py -- work/anim.blend $O/clips_q.png q Standing,Walking,Running,Attack,Spit,Hit,Death,Fidget 6 > work/sheet.log 2>&1
"${B[@]}" --python scripts/clip_sheet.py -- work/anim.blend $O/clips_side.png side Walking,Attack,Spit,Death 6 >> work/sheet.log 2>&1
grep -E "TILES|Error|Trace" work/sheet.log
"${B[@]}" --python scripts/export_skeleton.py > work/export.log 2>&1; grep -E "EXPORT_DONE|Error|Trace" work/export.log
cd "$P/eggs"
for name in hh_egg_cluster hh_egg_cluster_burst hh_brood_eggsac; do
  [ -f meshy/$name/upload_v1.glb ] || "${B[@]}" --python scripts/prep_uv.py -- $name v1 > work/$name/prep.log 2>&1
  grep -E "LOD0 tris|UV_REPORT|FALLBACK|PREP_DONE|Error|Traceback" work/$name/prep.log
  python3 "$P/../claude_shared/texture_quality.py" work/$name/upload_mat.glb --json work/$name/upload_quality.json --heatmap work/$name/upload_heat > work/$name/upload_quality.txt 2>&1
  python3 scripts/check_layout.py $name
done
for name in hh_egg_cluster_burst hh_brood_eggsac; do scripts/finish_inslot.sh $name; done
echo CHAIN2_DONE
