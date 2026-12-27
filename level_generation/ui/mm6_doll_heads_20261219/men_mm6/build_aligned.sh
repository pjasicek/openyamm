#!/bin/bash
# One man from Qwen's two quality-only paintings to his layers: bash men_mm6/build_aligned.sh <letter> [seed A] [seed C]
# align.py (skipped while test_q/al<pose>.png is newer than its painting) -> quality_pose.py -> own_outline.py -> build.sh
cd "$(dirname "$0")/.."
m=$1; W=work/men_mm6/male$m; Q=$W/test_q
tint=$(python -c "import json; print(','.join(map(str, json.load(open('men_mm6/own_outline.json'))['$m'].get('tint', []))))")
declare -A seed=([A]=${2:-1} [C]=${3:-1})
for p in A C; do
  q=$Q/q${p}_s${seed[$p]}.png
  if [ ! $Q/al$p.png -nt $q ] || [ "$(cat $Q/al$p.from 2>/dev/null)" != "$q $tint" ]; then
    python men_mm6/align.py $Q/in_$p.png $q $W/poses/maskP_$p.png $Q/al$p.png --tint "$tint" > $Q/al$p.log && echo "$q $tint" > $Q/al$p.from &
  fi
done
wait
python men_mm6/quality_pose.py $m A $Q/alA.png --chroma 14 --depth 12 > /dev/null && cp $W/final/qwen_poseA.png $W/final/qwen_poseA.quality.png &
python men_mm6/quality_pose.py $m C $Q/alC.png --chroma 14 --depth 12 > /dev/null &
wait
python men_mm6/own_outline.py $m $Q/alA.png || exit 1
T=$W/template CHECK="--grow 50,60,330,720" bash men_mm6/build.sh $m $W/layers_own
