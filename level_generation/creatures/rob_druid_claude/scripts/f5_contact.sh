#!/usr/bin/env bash
# The right hand is free before and after the Attack hold. Keep the full
# report on both sides and compare every frame with the pre-F5 reports.
set -euo pipefail
p="$(dirname "$(dirname "$(realpath "$0")")")"
c="$(dirname "$p")"
py="$c/claude_shared/gltf_venv/bin/python"
g="$p/review/gates/f5"
mkdir -p "$g"
for side in L R; do
    report="$g/grip.$side.json"
    code=0
    "$py" "$c/rise_of_baa/scripts/grip_audit_gate.py" "$p/export/rob_druid.glb" \
      --side "$side" --prop "$p/base/mm7_m218_spear.glb" --node Spear --json "$report" > "$g/grip.$side.log" || code=$?
    [[ $code == 0 || $code == 1 ]]
    diff <(jq -S '.clips' "$p/work/resume/base.$side.json") <(jq -S '.clips' "$report")
done
jq -e 'all(.clips | to_entries[] | select(.key != "Death" and .key != "Dead"); .value.summary.failing_frames == 0)' \
    "$g/grip.L.json"
jq -e '[.clips.Attack.frames[] | select(.t>=0.1881 and .t<=1.0866)] |
       length == 44 and all(.[]; .fails | length == 0)' "$g/grip.R.json"
