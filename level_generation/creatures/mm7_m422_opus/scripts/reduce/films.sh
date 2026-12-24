#!/usr/bin/env bash
# films.sh body <tag> <glb> | shadows <tag> <glb>: body: every far level at its shown size; shadows: colour LOD0, shadow quality 3, sun at 08:00 and 15:30, natural levels at 1200, 550, 300 px and every shadow level S1 to S3 forced at 550 px
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; T=$P/scripts/reduce; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; k=$1; t=$2; g=$3
[[ $k == body ]] && $PY $T/film.py mm7_m422 $t $g ${FILM:-}
S="clear=1 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 views=sf,ss,sb,wk,at,ab,dh"
[[ $k == shadows ]] && { for h in 08:00 15:30; do $PY $T/film.py mm7_m422 s${t}_${h%%:*} $g $S shots=0:1200,0:550,0:300 time=$h; done
for l in ${LEVELS:-1 2 3}; do $PY $T/one_shadow.py $g $l $W/tmp/f$l/mm7_m422.glb; $PY $T/film.py mm7_m422 s${t}_f$l $W/tmp/f$l/mm7_m422.glb $S shots=0:550 time=15:30; done; }
exit 0
