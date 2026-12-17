#!/usr/bin/env bash
# Grip fixes: which hand is open in the zombie A/B fix's Attack shots (coordinator: "the fingers straight and spread
# past the club")? The club (mm7_m438_forearm) is a severed forearm with its own open hand next to the grip.
# 1. the fixed body alone (fix_list row zombie_ab_noprop: no prop attached), 0.45 m, Attack 0.9 s and contact 1.182 s;
# 2. the fix with the club at 0.45 m, same moments;
# 3. the installed body with the original club at 1.2 m (the club's look before thinning).
# Sheets: fixes/zombie_ab_noprop_sheet.png, fixes/zombie_ab_after_mid_sheet.png, fixes/zombie_ab_before_far_sheet.png.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
F=$A/fixes
grep -q '^zombie_ab_noprop' "$F/fix_list.tsv" || printf 'zombie_ab_noprop\tfix\trob_zombie A/B (fix, club hidden)\tno prop (the fist alone)\tL\tlevel_generation/creatures/rob_zombie_claude/work/grip/fist_ab_v3.glb\thandle:none\tSword\n' >> "$F/fix_list.tsv"
cp "$A/runs/zombie_ab_after.json" "$A/runs/zombie_ab_noprop.json"
"$G" "$S/grip_audit_viewer.py" zombie_ab_noprop | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" zombie_ab_noprop --dist 0.45 --at Attack:0.9 --at Attack:1.182 | tail -1
cp "$F/zombie_ab_after_sheet.png" "$F/zombie_ab_after_sheet_default.png"
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" zombie_ab_after --dist 0.45 --at Attack:1.182 | tail -1
mv "$F/zombie_ab_after_sheet.png" "$F/zombie_ab_after_mid_sheet.png"
mv "$F/zombie_ab_after_sheet_default.png" "$F/zombie_ab_after_sheet.png"
cp "$A/zombie_ab_sheet.png" "$A/zombie_ab_sheet_default.png"
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" zombie_ab --dist 1.2 --at Attack:1.182 | tail -1
mv "$A/zombie_ab_sheet.png" "$F/zombie_ab_before_far_sheet.png"
mv "$A/zombie_ab_sheet_default.png" "$A/zombie_ab_sheet.png"
ls -la "$F"/zombie_ab_noprop_sheet.png "$F"/zombie_ab_after_mid_sheet.png "$F"/zombie_ab_before_far_sheet.png
