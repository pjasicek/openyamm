#!/usr/bin/env bash
# Lane F1 (brute goblin): the right fist re-solved tighter round the flail haft on the current export (the g3 settings
# plus --place and extra args), restore_rest.py (joint defaults back to the base's), grip gate on every clip, palm-view
# sheet. Usage: goblin_solve.sh <version> [extra solver args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_brute_goblin_claude
W=$P/work/grip_f1
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
v=$1; shift
mkdir -p "$W"
"$G" "$S/fist_solve_rob.py" "$P/export/rob_brute_goblin.glb" "$P/base/rob_brute_goblin_flail.glb" "$W/fist_$v.glb" \
    --socket Sword --radius 0.0133 --near 0.30 --grip -0.065,0.065 --thumb-twist-fix --keep-motion "$@" \
    > "$W/fist_$v.log" 2>&1
python3 "$repo/level_generation/creatures/rob_druid_claude/work/spearfix/restore_rest.py" "$P/base/mm7_m246.glb" \
    "$W/fist_$v.glb" "$W/cand_$v.glb" > "$W/restore_$v.log" 2>&1
tag=goblin_$v
grep -q "^$tag	" "$A/fixes/fix_list.tsv" || printf "$tag\tfix\trob_brute_goblin (F1 $v)\tflail\tR\tlevel_generation/creatures/rob_brute_goblin_claude/work/grip_f1/cand_$v.glb\tlevel_generation/creatures/rob_brute_goblin_claude/base/rob_brute_goblin_flail.glb\tSword\n" >> "$A/fixes/fix_list.tsv"
bash "$F1/sheet_tag.sh" "$tag" --views palm,back,distal,ulnar > /dev/null 2>&1
echo "== $v"; grep -E "^finger|^thumb|skin clearance|placement" "$W/fist_$v.log" | cut -c1-200
grep -E "^Standing|^Attack|^Death|GRIPAUDIT" "$A/runs/$tag.txt" | sed 's/  */ /g'
