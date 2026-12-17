#!/usr/bin/env bash
# Lane L6: arm clearance (l6_arm_clear.py, left arm and the staff on Staff) on the servant's pre-fix export and on the
# pass-2 fixed export, for comparison only (the output GLBs go to work/grip_fix and are not used).
set -uo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_servant_claude
W=$P/work/grip_fix
G=$C/claude_shared/gltf_venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
echo "== pre"
"$G" "$C/rise_of_baa/scripts/l6_arm_clear.py" "$P/work/before/rob_servant_pre_grip.glb" "$P/base/mm7_m274_staff.glb" \
    "$W/armclear2_pre.glb" Staff L 2>&1 | grep -v Warn | tail -12
echo "== after (pass 2)"
"$G" "$C/rise_of_baa/scripts/l6_arm_clear.py" "$P/export/rob_servant.glb" "$P/base/mm7_m274_staff.glb" \
    "$W/armclear2_after.glb" Staff L 2>&1 | grep -v Warn | tail -12
