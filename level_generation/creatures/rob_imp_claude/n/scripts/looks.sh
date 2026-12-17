#!/usr/bin/env bash
# look.py renders of a blend (full + zooms) stacked into one sheet per call.
# Usage: looks.sh <blend> <out stem> <attr|none> <pose|-> [zoom x,y,z,size] ...
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
blend=$1; out=$2; attr=$3; pose=$4; shift 4
rows=()
bash "$n/scripts/B.sh" look.py "$blend" "${out}_full" "$attr" "$pose" > /dev/null
python3 "$n/scripts/hstack.py" "${out}_full.png" "${out}_full".{0,1,2,3}.png > /dev/null
rows+=("full=${out}_full.png")
k=0
for z in "$@"; do
  bash "$n/scripts/B.sh" look.py "$blend" "${out}_z$k" "$attr" "$pose" "$z" > /dev/null
  python3 "$n/scripts/hstack.py" "${out}_z$k.png" "${out}_z$k".{0,1,2,3}.png > /dev/null
  rows+=("zoom $z=${out}_z$k.png"); k=$((k+1))
done
python3 "$n/scripts/before_after.py" "${out}.png" "${rows[@]}"
