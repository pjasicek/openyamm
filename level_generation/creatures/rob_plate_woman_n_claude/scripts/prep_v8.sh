#!/usr/bin/env bash
# v8 textures: the head set of every tier from the cleared head_v8 masters (head_set_pw.py V8), A's and B's hair and
# jaw bands painted into their body paint, the repacked body textures resampled again (repack_pw.py textures), and a
# textured preview per tier (probe/head_tex_preview.py -> review/head/head_v8_<t>_preview.png).
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
for t in a b c; do
  V8=1 python3 $P/scripts/head_set_pw.py $t 2>&1 | grep -E "ALIGN|V8|HEADSET|Error|Traceback"
  if [[ $t != c ]]; then python3 $P/scripts/repack_pw.py textures $t 2>&1 | grep -vi warn | tail -2; fi
  python3 $P/scripts/probe/head_tex_preview.py $t $P/textures/pw_head_${t}_basecolor.png $P/review/head/head_v8_${t}_preview.png
done
