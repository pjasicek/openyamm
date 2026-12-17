#!/usr/bin/env bash
# Lane F1, devil: the tighter whip fist on the project's current export (F2's candidate), its gates against that
# export, the grip sheets, then the candidate into export/ (the export before kept once in work/f1/).
# The fist: grip_solve_dv.py solve with FINGER_GAP=-0.003 (r6: +0.002) for index, middle, ring and thumb, the r6 pinky
# kept (scratch tag gm3p); handle placement fields of work/grip_v2.json unchanged.
# Usage: devil_final.sh <grip json (merged)>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
P=$repo/level_generation/creatures/rob_devil_claude
F1=$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
out=$repo/level_generation/creatures/rise_of_baa/audit_20261212/devil/fix_F1
W=$P/work/f1
mkdir -p "$W" "$out/gates"
cp "$1" "$W/grip_f1.json"
[ -f "$W/rob_devil_export_before_f1.glb" ] || cp "$P/export/rob_devil.glb" "$W/rob_devil_export_before_f1.glb"
"$G" "$P/scripts/fist_dv.py" keys "$W/rob_devil_export_before_f1.glb" "$W/rob_devil_f1.glb" "$W/grip_f1.json" | tail -1
for t in before_f1 f1; do
    b=$W/rob_devil_$t.glb; [ $t = before_f1 ] && b=$W/rob_devil_export_before_f1.glb
    "$G" "$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py" "$b" --side R \
        --handle-joints '^Whip_Grip$' --json "$out/gates/grip_$t.json" > "$out/gates/grip_$t.txt" 2>&1 &
done
j=$P/work/grip_v2.json
bash "$F1/devil_gates.sh" "$W/rob_devil_export_before_f1.glb" "$j" "$out/gates/project_before" \
    > "$out/gates/project_before.txt" 2>&1 &
bash "$F1/devil_gates.sh" "$W/rob_devil_f1.glb" "$W/grip_f1.json" "$out/gates/project_f1" > "$out/gates/project_f1.txt" 2>&1 &
wait
grep -h GRIPAUDIT "$out/gates/grip_before_f1.txt" "$out/gates/grip_f1.txt"
grep -h "^Standing" "$out/gates/grip_before_f1.txt" "$out/gates/grip_f1.txt" | cut -c1-250
for tag in devil_f1before devil_f1; do
    grep -q "^$tag	" "$A/fixes/fix_list.tsv" || {
        body=level_generation/creatures/rob_devil_claude/work/f1/rob_devil_f1.glb
        [ $tag = devil_f1before ] && body=level_generation/creatures/rob_devil_claude/work/f1/rob_devil_export_before_f1.glb
        printf "$tag\tfix\trob_devil (F1)\tburning whip\tR\t$body\thandle:^Whip_Grip\$\t-\n" >> "$A/fixes/fix_list.tsv"; }
    bash "$F1/sheet_tag.sh" "$tag" --views palm,back,distal,ulnar --at AttackMelee:0.48 > /dev/null 2>&1
    cp "$A/fixes/${tag}_sheet.png" "$out/" 2>/dev/null || cp "$A/${tag}_sheet.png" "$out/" 2>/dev/null
done
ls "$out"
