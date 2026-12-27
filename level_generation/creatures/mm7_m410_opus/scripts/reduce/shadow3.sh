#!/usr/bin/env bash
# shadow3.sh <candidate folder>: LOD0 (the same in both) with the shadow meshes of before and of the candidate at model_shadow_quality 3, close (1,200 px) and at the size where the next shadow copy comes in, morning and afternoon
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
for k in "s3old $P/work/before_reduce" "s3new $1"; do set -- $k; for t in 08:00 15:30; do bash $P/scripts/reduce/f.sh $1_${t%%:*} $2 views=sf,sb,ss,rn,at,ab shots=0:1200,1:500,2:200,3:88 set=video.shadows=true set=video.model_shadow_quality=3 time=$t | tail -1; done; done
for t in 08 15; do for s in "0 1200" "1 500" "2 200" "3 88"; do set -- $s; $PY $P/scripts/reduce/shcmp.py mm7_m410 $1 $2 $W/sheets/shadow_${t}_L$1.png s3old_$t s3new_$t; done; done
