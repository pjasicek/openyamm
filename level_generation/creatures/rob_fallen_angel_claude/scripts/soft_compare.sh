#!/usr/bin/env bash
# Forearm fix: before/after renders (soft_shots.py) of both forearms at rest, Standing and Attack, and one sheet per
# arm: rows rest / Standing / Attack, columns before front, after front, before outside, after outside (+ clay after).
# Usage: soft_compare.sh <before glb> <after glb> <out dir> <label>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
before=$1; after=$2; o=$3; label=$4
mkdir -p "$o"
poses=(rest Standing@0 Attack@0.9)
FA_VIEWS=front,side,back FA_MODES=tex timeout 900 "$G" "$here/scripts/soft_shots.py" "$before" "$o/before" "${poses[@]}" \
  2>&1 | grep -E "SOFT|Error|Trace" | cut -c1-160
FA_VIEWS=front,side,back FA_MODES=tex,clay timeout 900 "$G" "$here/scripts/soft_shots.py" "$after" "$o/after" "${poses[@]}" \
  2>&1 | grep -E "SOFT|Error|Trace" | cut -c1-160
for arm in R L; do
  files=()
  for p in rest Standing_0 Attack_0.9; do
    files+=("$o/before_${p}_${arm}_front_tex.png" "$o/after_${p}_${arm}_front_tex.png"
            "$o/before_${p}_${arm}_side_tex.png" "$o/after_${p}_${arm}_side_tex.png"
            "$o/before_${p}_${arm}_back_tex.png" "$o/after_${p}_${arm}_back_tex.png" "$o/after_${p}_${arm}_side_clay.png")
  done
  python3 "$here/scripts/forearm_sheet.py" "$o/sheet_${arm}.png" 7 520 \
    "$label, ${arm} forearm: rows rest / Standing 0 s / Attack 0.9 s; before | after pairs (front, outside, back), clay after" \
    "${files[@]}"
done
