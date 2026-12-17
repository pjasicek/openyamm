#!/usr/bin/env bash
# Grip audit: gate + sheet for a body and its props. Usage: grip_audit_run.sh <body glb> <spear glb> <glaive glb> <tag>
# Writes review/grip_audit/gate_{spear,glaive}_<tag>.{json,txt} and grip_sheet_{a,b,c}_<tag>.png (B and C share the
# glaive gate: same body, clips and glaive; the skins differ only in colour, which the flat-colour sheet does not show).
set -euo pipefail
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude
s=$p/scripts
o=$p/review/grip_audit
body=$1; spear=$2; glaive=$3; tag=$4
python3 "$s/grip_audit_gate.py" "$body" "$spear" "$o/gate_spear_$tag" > "$o/gate_spear_$tag.log" 2>&1 &
pa=$!
python3 "$s/grip_audit_gate.py" "$body" "$glaive" "$o/gate_glaive_$tag" > "$o/gate_glaive_$tag.log" 2>&1 &
pb=$!
wait $pa
wait $pb
python3 "$s/grip_audit_sheet.py" "$o/gate_spear_$tag.json" "$o/grip_sheet_a_$tag.png" "Tier A Soldier of Baa: spear ($tag)" &
python3 "$s/grip_audit_sheet.py" "$o/gate_glaive_$tag.json" "$o/grip_sheet_b_$tag.png" "Tier B Guard of Baa: glaive ($tag)" &
python3 "$s/grip_audit_sheet.py" "$o/gate_glaive_$tag.json" "$o/grip_sheet_c_$tag.png" "Tier C Lieutenant of Baa: glaive ($tag; same body, clips and glaive as B)" &
wait
grep -v '^  worst' "$o/gate_spear_$tag.txt"
grep -v '^  worst' "$o/gate_glaive_$tag.txt"
