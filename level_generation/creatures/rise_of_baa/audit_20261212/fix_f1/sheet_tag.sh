#!/usr/bin/env bash
# Lane F1: gate run, viewer and close-up sheet of one grip row (audit_list.tsv or fixes/fix_list.tsv).
# Usage: sheet_tag.sh <tag> [grip_audit_shots.py args...]  -> grip_audit/<tag>_sheet.png
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
tag=$1; shift
bash "$A/work/run_one.sh" "$tag"
"$G" "$S/grip_audit_viewer.py" "$tag" | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "$tag" "$@" 2>&1 | tail -2
