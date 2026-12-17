#!/usr/bin/env bash
# Lane F1 (wolf raider): the rider's right fist re-solved tighter round the scimitar grip on the r7 export. The blade
# and its Sword socket are untouched (no --place), so the slash keeps its blow time and edge lead; the fist is one
# constant pose in every clip, as the rig's was. Then the grip gate on every clip and the palm-view sheet.
# Usage: wolf_solve.sh <version> [extra solver args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_wolf_raider_claude
W=$P/work/f1
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
v=$1; shift
mkdir -p "$W"
src=${SRC:-$W/rob_wolf_raider_r7.glb}
prop=${PROP:-level_generation/creatures/rob_wolf_raider_claude/export/rob_wolf_raider_scimitar.glb}  # repo-relative
[ -f "$W/rob_wolf_raider_r7.glb" ] || cp "$P/export/rob_wolf_raider.glb" "$W/rob_wolf_raider_r7.glb"
"$G" "$S/fist_solve_rob.py" "$src" "$repo/$prop" "$W/fist_$v.glb" \
    --socket Sword --radius 0.031 --near 0.20 --grip -0.08,0.11 --wrap "$@" > "$W/fist_$v.log" 2>&1
tag=wolf_$v
grep -q "^$tag	" "$A/fixes/fix_list.tsv" || printf "$tag\tfix\trob_wolf_raider (F1 $v)\tscimitar\tR\tlevel_generation/creatures/rob_wolf_raider_claude/work/f1/fist_$v.glb\t$prop\tSword\n" >> "$A/fixes/fix_list.tsv"
[ -n "${NOSHEET:-}" ] && bash "$A/work/run_one.sh" "$tag" > /dev/null 2>&1
[ -z "${NOSHEET:-}" ] && bash "$F1/sheet_tag.sh" "$tag" --views palm,back,distal,ulnar > /dev/null 2>&1
echo "== $v"; grep -E "^finger|^thumb|skin clearance" "$W/fist_$v.log" | cut -c1-200
grep -E "^Standing|^AttackMelee|GRIPAUDIT" "$A/runs/$tag.txt" | sed 's/  */ /g' | cut -c1-260
