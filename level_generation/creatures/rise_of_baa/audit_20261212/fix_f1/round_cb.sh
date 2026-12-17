#!/usr/bin/env bash
# Lane F1: swordsman full grip with the handle moved toward/past the knuckle line (negative channel-back), thumb over
# the front; gate on every clip and the palm-view sheet. Usage: round_cb.sh <suffix> <cb>... (extra args in EXTRA)
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
W=level_generation/creatures/rob_swordsman_claude/work/grip
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
suf=$1; shift
prop=assets_source/worlds/mm7/models/mm7_m406_sword.glb
one() {
    local cb=$1 v="${suf}cb${1}"
    "$G" "$S/fist_solve_rob.py" "$repo/assets_source/engine/models/rob_swordsman.glb" "$repo/$prop" "$repo/$W/fist_$v.glb" \
        --socket Sword --radius 0.013 --grip -0.075,0.085 --place --channel-back "$cb" --wrap --keep-motion \
        --thumb-min-flex 15 --thumb-front 10 --thumb-front-cos 0.8 ${EXTRA:-} > "$repo/$W/fist_$v.log" 2>&1
    grep -q "^swordsman_$v	" "$A/fixes/fix_list.tsv" || printf "swordsman_$v\tfix\trob_swordsman (F1 $v)\tsword\tR\t$W/fist_$v.glb\t$prop\tSword\n" >> "$A/fixes/fix_list.tsv"
    bash "$F1/sheet_tag.sh" "swordsman_$v" --views palm,back,distal,ulnar --at Attack:0.75 > /dev/null 2>&1
    echo "== $v"; grep -E "^finger|^thumb|placement" "$repo/$W/fist_$v.log" | cut -c1-200
    grep -E "^Standing|GRIPAUDIT" "$A/runs/swordsman_$v.txt"
}
for cb in "$@"; do one "$cb" & done
wait
