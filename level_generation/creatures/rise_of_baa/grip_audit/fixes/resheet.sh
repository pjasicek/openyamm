#!/usr/bin/env bash
# Grip fixes: gate, viewer and close-up sheet of one fix_list.tsv row, and its before/after sheet with the audit row.
# Usage: resheet.sh <audit tag> <fix tag> [grip_audit_shots.py args, e.g. --at Attack:0.92]
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
atag=$1; ftag=$2; shift 2
bash "$A/work/run_one.sh" "$ftag"
python3 "$A/fixes/fix_verdict.py" "$A/runs/$ftag.json"
"$G" "$S/grip_audit_viewer.py" "$ftag" | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$ftag" "$@" 2>&1 | tail -1
[ -f "$A/fixes/${atag}_before_sheet.png" ] || cp "$A/${atag}_sheet.png" "$A/fixes/${atag}_before_sheet.png"
python3 "$S/grip_before_after.py" "$A/fixes/${atag}_before_sheet.png" "$A/fixes/${ftag}_sheet.png" \
    "$A/fixes/${atag}_before_after.png" | tail -1
