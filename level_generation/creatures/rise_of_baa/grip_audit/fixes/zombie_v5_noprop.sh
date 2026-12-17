#!/usr/bin/env bash
# Grip fixes: the zombie A/B v5 fist with the club hidden, shot like zombie_ab_v5_mid_sheet.png (0.45 m, Attack 0.9
# and the contact frame 1.182 s), and crops of those two rows with and without the club: whose fingers are straight.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
F=$A/fixes
grep -q '^zombie_ab_v5_noprop' "$F/fix_list.tsv" || printf 'zombie_ab_v5_noprop\tfix\trob_zombie A/B (fix v5, club hidden)\tno prop (the fist alone)\tL\tlevel_generation/creatures/rob_zombie_claude/work/grip/fist_ab_v5.glb\thandle:none\tSword\n' >> "$F/fix_list.tsv"
cp "$A/runs/zombie_ab_v5.json" "$A/runs/zombie_ab_v5_noprop.json"
"$G" "$S/grip_audit_viewer.py" zombie_ab_v5_noprop | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" zombie_ab_v5_noprop --dist 0.45 --at Attack:1.182 | tail -1
python3 "$F/pair_crop.py" "$F/zombie_ab_v5_mid_sheet.png" "$F/zombie_ab_v5_noprop_sheet.png" 2 "$F/zombie_ab_v5_attack0.9_club_vs_noclub.png"
python3 "$F/pair_crop.py" "$F/zombie_ab_v5_mid_sheet.png" "$F/zombie_ab_v5_noprop_sheet.png" 3 "$F/zombie_ab_v5_contact_club_vs_noclub.png"
