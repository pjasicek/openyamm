#!/bin/bash
# Fit every outfit painting A_v_s<seed>.png of the men onto the MMerge outline: face, hands and feet stay rigid
# (fitA_v_s<seed>.png, cut to the mask; freeA_v_s<seed>.png, the painting's own silhouette as alpha). Padded frame.
cd "$(dirname "$0")/.."
for m in ${@:-a b c d e f g h}; do
  W=work/men_mm6/male$m
  R=$(python -c "
import json
f = json.load(open('work/men_mm6/face_rigid.json'))['$m']
p = json.load(open('work/men_mm6/parts_rigid.json'))['$m']
print(' '.join('--rigid ' + ','.join(map(str, e)) for e in [f] + p))")
  for f in $W/A_v_s?.png; do
    [ -f "$f" ] || continue
    b=$(basename $f); out=$W/fit$b; [ -f $out ] && continue
    python fit_warp.py $f $W/poses/maskP_A.png $out --grey --no-shadow $R --free-out $W/free${b#A} | tail -1
  done
done
