#!/usr/bin/env bash
# Lane F1: swordsman with lengthened fingers (rob_swordsman_claude/scripts/lengthen_fingers.py): fist solve with the
# fist_r2full settings on a lengthened body, gate on every clip, palm-view sheet.
# Usage: round_long.sh <tag> <body glb rel to repo> [extra solver args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
W=level_generation/creatures/rob_swordsman_claude/work/fingers
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
v=$1; body=$2; shift 2
prop=assets_source/worlds/mm7/models/mm7_m406_sword.glb
"$G" "$S/fist_solve_rob.py" "$repo/$body" "$repo/$prop" "$repo/$W/fist_$v.glb" \
    --socket Sword --radius 0.013 --grip -0.075,0.085 ${PLACE---place} --wrap --keep-motion \
    --thumb-min-flex 15 "$@" > "$repo/$W/fist_$v.log" 2>&1
grep -q "^swordsman_$v	" "$A/fixes/fix_list.tsv" || printf "swordsman_$v\tfix\trob_swordsman (F1 $v)\tsword\tR\t$W/fist_$v.glb\t$prop\tSword\n" >> "$A/fixes/fix_list.tsv"
bash "$F1/sheet_tag.sh" "swordsman_$v" --views palm,back,distal,ulnar --at Attack:0.75 > /dev/null 2>&1
echo "== $v"; grep -E "^finger|^thumb|skin clearance" "$repo/$W/fist_$v.log" | cut -c1-200
grep -E "^Standing|^Attack|GRIPAUDIT" "$A/runs/swordsman_$v.txt"
