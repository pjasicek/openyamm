#!/usr/bin/env bash
# Inside ONE hive slot: skeleton export (mesh node BroodBody) -> runtime build -> far LODs (lod_repair) for the Brood.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
R=/home/pjasicek/github/OpenYAMM
LR=$R/level_generation/creatures/lod_repair_claude
B=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
cd "$P"
[ "${KNEE:-0}" = 1 ] && "${B[@]}" --python scripts/knee_blend.py 2>&1 | grep -E "KNEE_BLEND|Error|Trace"
"${B[@]}" --python scripts/export_skeleton.py -- --no-ao > work/export.log 2>&1; grep -E "EXPORT_DONE|Error|Trace" work/export.log
scripts/build_runtime.sh 2>&1 | tail -4
LOD_REPAIR_PYTHON=$LR/venv/bin/python LOD_REPAIR_RUN=k7b_brood $LR/venv/bin/python $LR/scripts/repair.py --world hesper \
  --source work/body_detailed.glb hh_brood > work/lod_repair.log 2>&1; tail -4 work/lod_repair.log
echo CHAIN4_DONE
