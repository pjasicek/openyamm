#!/usr/bin/env bash
# Grip fixes, soldier: the AttackThrust pass alone with --debug (round shortfalls per frame), both props.
# Usage: debug_thrust.sh <version tag> [support_hand_rob.py args]
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; shift
spear=$repo/assets_source/engine/models/rob_soldier_spear.glb
glaive=$repo/assets_source/engine/models/rob_soldier_glaive.glb
"$G" "$S/support_hand_rob.py" "$D/support_v28_p1.glb" "$D/dbg_thrust_$v.glb" --props "$spear,$glaive" --socket Xbase \
    --side L --fist "$D/fist_L_0.016.glb.fist.json" --clips AttackThrust --s-range=0.10,1.40 --follow --max-slide 0.45 \
    --fps 240 --out-clear-palm 0.12 --debug "$@" > "$D/dbg_thrust_$v.log" 2>&1
echo "exit $?"
grep -E "clear r0 " "$D/dbg_thrust_$v.log" | awk 'NR % 4 == 1' | cut -c1-120; echo '-- last round'; grep -E 'clear r8 ' "$D/dbg_thrust_$v.log" | cut -c1-120
grep -E "^AttackThrust \{" "$D/dbg_thrust_$v.log" | cut -c1-300
