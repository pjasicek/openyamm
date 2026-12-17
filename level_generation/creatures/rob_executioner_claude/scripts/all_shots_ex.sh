#!/usr/bin/env bash
# Shots of every tier and the sheets: review/sheet_<tier>_{stand,head,clips,clips2}.png (clips: walk, the scythe
# swing's windup, side and sweep; clips2: the sweep from the front, hit, the scythe falling in Death, Death, Dead)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
for t in ex_a ex_b ex_c; do
  bash "$here/scripts/shots_ex.sh" "$t" > /dev/null
  S="$here/review/shots_$t"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_stand.png" "$S/st_q.png" "$S/st_f.png" "$S/st_l.png" "$S/st_b.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_head.png" "$S/head_f.png" "$S/head_q.png" "$S/head_l.png" "$S/feet_q.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_clips.png" "$S/walk_l.png" "$S/att_w.png" "$S/att_l.png" "$S/att_q.png"
  python3 "$here/scripts/montage.py" "$here/review/sheet_${t}_clips2.png" "$S/att_f.png" "$S/hit_q.png" "$S/die_q.png" "$S/die_l.png" "$S/dead_q.png"
done
