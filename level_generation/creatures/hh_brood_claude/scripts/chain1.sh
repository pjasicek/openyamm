#!/usr/bin/env bash
# Inside ONE hive slot: Brood UVs -> Brood clips -> egg-cluster / burst / sac UV prep (no paid step here).
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
cd "$P"
[ -f export/body_upload.glb ] || "${B[@]}" --python scripts/uv.py > work/uv.log 2>&1; grep -E "UV_REPORT|UV_DONE|FALLBACK|Error|Trace" work/uv.log
"${B[@]}" --python scripts/anim.py > work/anim.log 2>&1; grep -E "FOOTHOLD|CLIP|ANIM_DONE|Error|Trace" work/anim.log
cd "$P/eggs"
for name in hh_egg_cluster hh_egg_cluster_burst hh_brood_eggsac; do
  mkdir -p work/$name
  [ -f meshy/$name/upload_v1.glb ] || "${B[@]}" --python scripts/prep_uv.py -- $name v1 > work/$name/prep.log 2>&1
  grep -E "DROPPED|RETURN|LOD0 tris|UV_REPORT|FALLBACK|PREP_DONE|Error|Traceback" work/$name/prep.log
done
echo CHAIN1_DONE
