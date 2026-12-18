#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
views=(head_06 head_07 head_08 head_09 head_10)
for t in a b c; do
    for v in front turn side back edge below rear; do views+=("${t}_$v"); done
done
for d in 2 4; do
    for a in 0 27 -90 90 180; do views+=("eye_${d}_$a"); done
done
python3 -B "$s/company.py"
bash "$s/rebuild.sh" lit "${views[@]}" hand_L hand_R cuff_L cuff_R bow tie chest shoes pfem pman gua
python3 -B "$s/sheets.py"
