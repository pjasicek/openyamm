#!/bin/bash
# Qwen's quality-only repaint of MMerge's own doll, poses A and C (the route the user chose on 2026-12-24/25):
# the portrait laid on the smoothed pose, image 2 the portrait, edit at denoise 1.0. bash men_mm6/run_quality.sh [letters]
cd "$(dirname "$0")/.."
for m in ${@:-a c d e f g h}; do
  W=work/men_mm6/male$m; Q=$W/test_q; mkdir -p $Q
  read s d <<< "$(python -c "import json; v = json.load(open('work/men_mm6/head_place.json'))['$m']; print(v[0], f'{v[1]},{v[2]}')")"
  for p in A C; do
    python men_mm6/head_in.py $m $W/poses/inP_${p}_soft2.png $Q/head_$p.png --scale $s --shift=$d --frame $Q/in_$p.png
    rm -f $Q/in_$p.strip.png
  done
  [[ $m == [acdh] ]] && python men_mm6/no_strip.py $m  # a rest of maleb's vest in MMerge's arm layers
  for p in A C; do
    for seed in ${SEEDS:-1}; do
      out=$Q/q${p}_s$seed.png; [ -f $out ] && continue
      python qwen_edit.py $out prompts/men_quality_only.txt $Q/in_$p.png $W/ref_portrait.png --seed $seed --denoise 1.0 | tail -1
      echo "male$m pose $p seed $seed: $(date +%T)"
    done
  done
done
echo QUALITY DONE
