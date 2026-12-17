#!/usr/bin/env bash
# Grip fixes: one zombie A/B candidate (fist_ab_<ver> round forearm_thin<scale>) as a fix_list row zombie_ab_<ver>,
# its gate (run_one.sh), viewer, and two sheets: 0.45 m (the fist) and 1.2 m (does the club still read as a forearm),
# each with the Attack contact frame (1.182 s). Sheets: fixes/zombie_ab_<ver>_{mid,far}_sheet.png.
# Usage: zombie_variant.sh <ver, e.g. v5> <scale, e.g. 0.65>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
F=$A/fixes
v=$1; sc=$2; tag=zombie_ab_$v
grep -q "^$tag	" "$F/fix_list.tsv" || printf '%s\tfix\trob_zombie A/B (fix %s)\tforearm club, thinned to %s at the hand\tL\tlevel_generation/creatures/rob_zombie_claude/work/grip/fist_ab_%s.glb\tlevel_generation/creatures/rob_zombie_claude/work/grip/forearm_thin%s.glb\tSword\n' "$tag" "$v" "$sc" "$v" "$sc" >> "$F/fix_list.tsv"
bash "$A/work/run_one.sh" "$tag" | tail -1
python3 "$F/fix_verdict.py" "$A/runs/$tag.json"
"$G" "$S/grip_audit_viewer.py" "$tag" | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist 0.45 --at Attack:1.182 | tail -1
mv "$F/${tag}_sheet.png" "$F/${tag}_mid_sheet.png"
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist 1.2 --at Attack:1.182 | tail -1
mv "$F/${tag}_sheet.png" "$F/${tag}_far_sheet.png"
