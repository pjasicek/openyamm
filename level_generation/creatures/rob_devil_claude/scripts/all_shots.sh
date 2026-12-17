#!/usr/bin/env bash
# Shots of every tier and the sheets: review/sheet_<tier>_{stand,head,clips,clips2}.png
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
for t in dv_a dv_b dv_c; do
  bash "$here/scripts/shots.sh" "$t" > /dev/null
  S="$here/review/shots_$t"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_stand.png" "$S/st_q.png" "$S/st_f.png" "$S/st_l.png" "$S/st_b.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_head.png" "$S/head_f.png" "$S/head_q.png" "$S/head_l.png" "$S/feet_q.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_clips.png" "$S/walk_l.png" "$S/att_w.png" "$S/att_l.png" "$S/att_q.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_clips2.png" "$S/walk_q.png" "$S/hit_q.png" "$S/die_l.png" "$S/dead_q.png"
done
