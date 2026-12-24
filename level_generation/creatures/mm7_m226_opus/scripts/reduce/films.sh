#!/usr/bin/env bash
# films.sh body|shadow <tag>: tag old = the installed files, else work/reduce/cand/<tag>. body: far levels at their largest shown size (options in FILM). shadow: colour LOD0, shadow quality 3, two suns, natural size and each shadow level alone
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; T=$P/scripts/reduce; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; t=$2; D=$W/cand/$t; [[ $t == old ]] && D=$W/old; w="weapon=$D/mm7_m226_sword_opus.glb"
[[ $1 == body ]] && $PY $T/film.py mm7_m226 $t $D/mm7_m226.glb $w ${FILM:-}
S="clear=1 shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 views=sf,ss,sb,wk,at,ab,dh"
[[ $1 == shadow ]] && { for h in 08:00 15:30; do $PY $T/film.py mm7_m226 s_${t}_${h%%:*} $D/mm7_m226.glb $w $S shots=0:1200,0:550 time=$h; done
for l in 1 2 3; do $PY $T/one_shadow.py $D/mm7_m226.glb $l $W/tmp/f$l/mm7_m226.glb; $PY $T/film.py mm7_m226 s_${t}_f$l $W/tmp/f$l/mm7_m226.glb $w $S shots=0:550 time=15:30; done; }
exit 0
