#!/usr/bin/env bash
# Grip fixes: "before" sheets of the installed soldier's left hand (fix_list rows soldier_<prop>_L_before on the
# installed body, the audit's gate json), at the same moments as the candidate's sheets (shots_<ver>.sh).
# Usage: shots_before.sh   -> fixes/soldier_spear_L_before_sheet.png, fixes/soldier_glaive_L_before_sheet.png
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
F=$A/fixes
shoot() {  # <prop> Clip:t ...
    local p=$1; shift
    local tag=soldier_${p}_L_before
    grep -q "^$tag	" "$F/fix_list.tsv" || printf '%s\tfix\trob_soldier (installed, before the support-hand fix)\t%s, left hand\tL\tassets_source/engine/models/rob_soldier.glb\tassets_source/engine/models/rob_soldier_%s.glb\tXbase\n' "$tag" "$p" "$p" >> "$F/fix_list.tsv"
    cp "$A/runs/soldier_${p}_L.json" "$A/runs/$tag.json"
    "$G" "$S/grip_audit_viewer.py" "$tag" | tail -1
    local ats=()
    for a in "$@"; do ats+=(--at "$a"); done
    "$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" --dist 0.7 "${ats[@]}" | tail -1
}
shoot spear AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 Attack2:0.4
shoot glaive Attack:0.167 Attack:0.35 Attack:0.542 Attack:0.562 Attack2:0.23
