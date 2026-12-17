#!/usr/bin/env bash
# Grip fixes: viewer shots of a soldier support-hand candidate's left hand with one prop (fix_list row
# soldier_<prop>_L_<ver>, gate json reused from solve.sh), at the moments given.
# Usage: shots.sh <ver> <spear|glaive> <dist m> Clip:t [Clip:t ...]   -> fixes/soldier_<prop>_L_<ver>_sheet.png
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
F=$A/fixes
D=$F/soldier_work
v=$1; p=$2; dist=$3; shift 3
tag=soldier_${p}_L_$v
grep -q "^$tag	" "$F/fix_list.tsv" || printf '%s\tfix\trob_soldier (support hand %s)\t%s, left hand on the shaft\tL\tlevel_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work/support_%s.glb\tassets_source/engine/models/rob_soldier_%s.glb\tXbase\n' "$tag" "$v" "$p" "$v" "$p" >> "$F/fix_list.tsv"
cp "$D/gate_${p}_L_$v.json" "$A/runs/$tag.json"
"$G" "$S/grip_audit_viewer.py" "$tag" | tail -1
ats=()
for a in "$@"; do ats+=(--at "$a"); done
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist "$dist" "${ats[@]}" | tail -1
