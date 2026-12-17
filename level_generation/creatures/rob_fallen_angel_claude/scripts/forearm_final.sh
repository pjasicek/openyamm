#!/usr/bin/env bash
# Forearm fix (rob_fix_fa, 2026-12-12): the runtime GLB from a ring revision, the grip fix again, gates.
#   1. build_runtime_fa.sh <rev> with the revision's maps (work/forearm/rob_fa_<rev>_*) -> export/rob_fallen_angel.glb
#   2. fist_solve_rob.py on it with the installed grip fix's settings (work/grip/fist_v2.glb.fist.json: radius 1.08 cm,
#      grip -0.07..0.07, wrap, pack, keep motion, thumb flex >= 15) -> work/grip/fist_<grip>.glb, grip_audit_gate.py and
#      the held-frame verdict; the solved body becomes export/rob_fallen_angel.glb
# Usage: forearm_final.sh <rev> <grip version>      Env: FA_TOKEN (the lease token for the Blender steps)
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
rev=$1; gv=$2
e=$here/export/rob_fallen_angel
prop=$repo/assets_source/worlds/mm7/models/mm7_m150_sword.glb
MAPS=$here/work/forearm/rob_fa_$rev bash "$here/scripts/build_runtime_fa.sh" "$rev" || { echo "BUILD FAILED"; exit 1; }
cp "$e.glb" "$here/work/grip/rob_fallen_angel_export_before_grip_$rev.glb"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
"$G" "$S/fist_solve_rob.py" "$e.glb" "$prop" "$here/work/grip/fist_$gv.glb" --side R --socket Sword --radius 0.0108 \
  --grip -0.07,0.07 --wrap --pack --keep-motion --thumb-min-flex 15 > "$here/work/grip/fist_$gv.log" 2>&1
echo "solve exit $?"
grep -E "skin clearance|WROTE|channels|Error|error" "$here/work/grip/fist_$gv.log" | cut -c1-200
"$G" "$S/grip_audit_gate.py" "$here/work/grip/fist_$gv.glb" --side R --prop "$prop" --node Sword \
  --json "$here/work/grip/gate_$gv.json" > "$here/work/grip/gate_$gv.txt" 2>&1
echo "gate exit $?"
python3 "$A/fixes/fix_verdict.py" "$here/work/grip/gate_$gv.json"
cp "$here/work/grip/fist_$gv.glb" "$e.glb"
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" 2>&1 | grep WINDING
sha256sum "$e.glb"
