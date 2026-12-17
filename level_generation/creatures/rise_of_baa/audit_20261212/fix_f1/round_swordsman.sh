#!/usr/bin/env bash
# Lane F1: swordsman candidates with the thumb over the front: full grip and grip thinned to 0.75/0.65; gate (all clips)
# and palm-view sheets. Usage: round_swordsman.sh <suffix> [extra solver args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
W=level_generation/creatures/rob_swordsman_claude/work/grip
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
suf=$1; shift
COMMON="--grip -0.075,0.085 --place --wrap --keep-motion --thumb-min-flex 15 --thumb-front 10 --thumb-front-cos 0.8"
one() {
    local v=$1 prop=$2 r=$3; shift 3
    "$G" "$S/fist_solve_rob.py" "$repo/assets_source/engine/models/rob_swordsman.glb" "$repo/$prop" "$repo/$W/fist_$v.glb" \
        --socket Sword --radius "$r" $COMMON "$@" > "$repo/$W/fist_$v.log" 2>&1
    grep -q "^swordsman_$v	" "$A/fixes/fix_list.tsv" || printf "swordsman_$v\tfix\trob_swordsman (F1 $v)\tsword\tR\t$W/fist_$v.glb\t$prop\tSword\n" >> "$A/fixes/fix_list.tsv"
    bash "$F1/sheet_tag.sh" "swordsman_$v" --views palm,back,distal,ulnar --at Attack:0.75 > /dev/null 2>&1
    echo "== $v"; grep -E "^finger|^thumb" "$repo/$W/fist_$v.log" | cut -c1-160
    grep -E "^Standing|^Attack|GRIPAUDIT" "$A/runs/swordsman_$v.txt"
}
one "${suf}full" assets_source/worlds/mm7/models/mm7_m406_sword.glb 0.013 "$@" &
one "${suf}t75" $W/sword_thin0.75.glb 0.0097 "$@" &
one "${suf}t65" $W/sword_thin0.65.glb 0.0085 "$@" &
wait
