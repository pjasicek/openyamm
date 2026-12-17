#!/usr/bin/env bash
# Lane F1: measure the fingertip angle round the handle (grip_audit_gate.py tip_deg) on known loose and known good
# fists, Standing only. Known loose (audit 2026-12-12): swordsman, brute goblin. Good: the rest (gate calibration set,
# fixed fists). Output: fix_f1/tip_calibrate/<tag>.txt
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
S=$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py
A=$repo/assets_source
C=$repo/level_generation/creatures
O=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1/tip_calibrate
mkdir -p "$O"
CL=${CLIPS:-Standing}
run() {
    local tag=$1; shift
    "$G" "$S" "$@" --clips "$CL" --json "$O/$tag.json" > "$O/$tag.txt" 2>&1
    echo "$tag :: $(grep -E "^$CL " "$O/$tag.txt" | head -1)"
}
run swordsman "$A/engine/models/rob_swordsman.glb" --side R --prop "$A/worlds/mm7/models/mm7_m406_sword.glb" --node Sword &
run goblin "$C/rob_brute_goblin_claude/export/rob_brute_goblin.glb" --side R --prop "$C/rob_brute_goblin_claude/base/rob_brute_goblin_flail.glb" --node Sword &
run bar1 "$A/worlds/mm6/models/mm6_bar1.glb" --side R --prop "$A/worlds/mm6/models/mm6_bar1_sword.glb" --node Sword &
run titan "$A/engine/models/rob_titan.glb" --side R --prop "$A/engine/models/rob_titan_sword.glb" --node Sword &
wait
run harpy "$A/engine/models/rob_harpy.glb" --side R --prop "$A/worlds/mm7/models/mm7_m262_sword.glb" --node Sword &
run skeleton "$A/engine/models/rob_skeleton.glb" --side R --prop "$A/worlds/mm7/models/mm7_m398_sword.glb" --node Sword &
run devil "$A/engine/models/rob_devil.glb" --side R --handle-joints '^Whip_Grip$' &
run pzombie "$A/engine/models/rob_plague_zombie.glb" --side R --prop "$A/engine/models/rob_plague_zombie_pickaxe.glb" --node Sword_R &
wait
run crusader "$A/engine/models/rob_crusader.glb" --side R --prop "$A/worlds/mm6/models/mm6_kni_sword.glb" --node Sword &
run fallen_angel "$A/engine/models/rob_fallen_angel.glb" --side R --prop "$A/worlds/mm7/models/mm7_m150_sword.glb" --node Sword &
run recruit "$C/rob_recruit_claude/export/rob_recruit.glb" --side R --prop "$C/rob_recruit_claude/base/mm7_m226_sword.glb" --node Sword &
run soldier "$A/engine/models/rob_soldier.glb" --side R --prop "$A/engine/models/rob_soldier_spear.glb" --node Xbase &
wait
echo END
