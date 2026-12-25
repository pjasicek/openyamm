#!/usr/bin/env bash
# shadow3.sh: the shadow meshes of before and of the candidate at model_shadow_quality 3, close (1,200 px) and at the size where the next copy comes in, morning and afternoon -> work/reduce/sheets/shadow_*.png
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m432_opus; W=$P/work/reduce; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
for k in "s3old old" "s3new new"; do set -- $k; for t in 08:00 15:30; do bash $P/scripts/reduce/f.sh $1_${t%%:*} $2 views=sf,sb,ss,rn,at,ab shots=0:1200,1:500,2:200,3:88 set=video.shadows=true set=video.model_shadow_quality=3 time=$t 2>&1 | tail -1; done; done
for t in 08 15; do for s in "0 1200" "1 500" "2 200" "3 88"; do set -- $s; echo "== $t L$1"; $PY $P/scripts/reduce/shcmp.py mm8_m432 $1 $2 $W/sheets/shadow_${t}_L$1.png s3old_$t s3new_$t; done; done
