#!/usr/bin/env bash
# shadow_films.sh <cand tag> <shadow levels> <old too: 1|0>: colour LOD0 for all, shadow quality 3, two sun positions, installed against candidate; every shadow level alone in all slots at a size where it can appear
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m154_opus; W=$P/work/reduce; S=$P/scripts/reduce; V="$P/../claude_shared/gltf_venv/bin/python -B -W ignore"; t=$1; declare -A PX=([0]=1200 [1]=550 [2]=400 [3]=200)
for l in $2; do for h in 08:00 15:30; do for x in $([[ $3 == 1 ]] && echo old) $t; do [[ $x == old ]] && D=$W/before/plain || D=$W/cand/$x; q=$W/tmp/one/$x$l; mkdir -p $q; $V $S/one_shadow.py $D/mm7_m154.glb $l $q/mm7_m154.glb
  $V $S/film.py mm7_m154 sh${l}_${x}_${h%%:*} $q/mm7_m154.glb weapon=$D/mm7_m154_bow_opus.glb weapon=$D/mm7_m154_arrow_opus.glb views=sf,sb,wk,at,dh,dd shots=0:${PX[$l]} shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h; done
  echo "== S$l sun $h"; $V $S/s3sheet.py mm7_m154 sh${l}_old_${h%%:*} sh${l}_${t}_${h%%:*} ${PX[$l]} 0 $W/sheets/shadow_${t}_S${l}_${h%%:*}.png; done; done
