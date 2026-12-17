#!/usr/bin/env bash
# Audit lane F3 (2026-12-12): the forearm fix rebuild. uv_ex3.blend -> forearm_bridge_ex.py -> work/uv_ex4.blend ->
# build_runtime_ex.sh (export, clips, LODs, tiers, emission, far LOD ladder) -> the scythe chain on the kept prop and
# grip solve (SKIP_PROP=1 SKIP_SOLVE=1) -> gates_ex.sh (now with the graft seam gate) -> viewer <rev>.
# The e3 export is kept as work/f3/rob_executioner_e3.glb (and _body). Usage: scripts/f3_rebuild_ex.sh <rev>
# Log: work/f3/rebuild_<rev>.txt. Heavy steps take the priority slot (HEAVYSLOT_PRIO=1: the audit blocker).
set -uo pipefail
E=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude
rev=$1
L=$E/work/f3/rebuild_$rev.txt; : > "$L"
export HEAVYSLOT_PRIO=1
[[ -f $E/work/f3/rob_executioner_e3.glb ]] || cp $E/export/rob_executioner.glb $E/work/f3/rob_executioner_e3.glb
[[ -f $E/work/f3/rob_executioner_e3_body.glb ]] || cp $E/export/rob_executioner_body.glb $E/work/f3/rob_executioner_e3_body.glb
if [[ "${SKIP_BRIDGE:-0}" != 1 ]]; then
  CAP=8 bash $E/scripts/B.sh forearm_bridge_ex.py $E/work/uv_ex3.blend $E/work/uv_ex4.blend $E/work/f3/bridge.json >> "$L" 2>&1
  echo "bridge exit $?" >> "$L"
fi
bash $E/scripts/build_runtime_ex.sh $E/work/uv_ex4.blend >> "$L" 2>&1; echo "build exit $?" >> "$L"
cp $E/scripts/scythe_ex.sh $E/work/scythe_ex_run.sh
SKIP_PROP=1 SKIP_SOLVE=1 bash $E/work/scythe_ex_run.sh >> "$L" 2>&1; echo "scythe exit $?" >> "$L"
bash $E/scripts/gates_ex.sh >> "$L" 2>&1; echo "gates exit $?" >> "$L"
bash $E/scripts/viewer_ex.sh "$rev" >> "$L" 2>&1; echo "viewer exit $?" >> "$L"
sha256sum $E/export/rob_executioner.glb >> "$L"
echo F3_END >> "$L"
