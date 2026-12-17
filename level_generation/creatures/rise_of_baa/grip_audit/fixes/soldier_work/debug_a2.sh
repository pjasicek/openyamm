#!/usr/bin/env bash
# Grip fixes, soldier: the Attack2 pass alone with --debug (round shortfalls per frame and the term short), both props,
# on the installed body as solve.sh runs it.
# Usage: debug_a2.sh <tag> [support_hand_rob.py args]
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; shift
spear=$repo/assets_source/engine/models/rob_soldier_spear.glb
glaive=$repo/assets_source/engine/models/rob_soldier_glaive.glb
"$G" "$S/support_hand_rob.py" "$repo/assets_source/engine/models/rob_soldier.glb" "$D/dbg_a2_$v.glb" \
    --props "$spear,$glaive" --socket Xbase --side L --fist "$D/fist_L_0.016.glb.fist.json" --clips Attack2 \
    --s-range=0.10,0.78 --follow --max-slide 0.3 --min-hold 0.12 --fps 240 --out-clear-palm 0.12 --debug "$@" \
    > "$D/dbg_a2_$v.log" 2>&1
echo "exit $?"
grep -E "clear r0 " "$D/dbg_a2_$v.log" | awk 'NR % 3 == 1' | cut -c1-120
echo "-- last round"
grep -E "clear r8 " "$D/dbg_a2_$v.log" | cut -c1-120
grep -E "^Attack2 \{" "$D/dbg_a2_$v.log" | cut -c1-300
