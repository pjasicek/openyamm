#!/usr/bin/env bash
# Lane F1: close-up sheet of a fist with its prop hidden (row <tag>_noprop in fixes/fix_list.tsv, the gate run of
# <tag> reused for the camera). Usage: noprop_sheet.sh <tag> [shots args...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
tag=$1; shift
cp "$A/runs/$tag.json" "$A/runs/${tag}_noprop.json"
"$G" "$S/grip_audit_viewer.py" "${tag}_noprop" | tail -1
"$repo/tools/heavy.sh" 6 "$G" "$S/grip_audit_shots.py" "${tag}_noprop" "$@" | tail -1
