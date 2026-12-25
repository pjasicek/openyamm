#!/usr/bin/env bash
# shadow_films.sh <new.glb>: shadows on (quality 3), LOD0 in colour, every shadow mesh alone, old against new, two sun positions -> work/reduce/film/sh<level>_<old|new>_<hour>, sheets review/reduce/shadow_S<level>_<hour>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; D=$P/work/reduce; S=$P/scripts/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; declare -A PX=([0]=1000 [1]=550 [2]=400 [3]=200); mkdir -p $P/review/reduce $D/one
for l in 0 1 2 3; do for h in 08:00 15:30; do for x in old new; do f=$1; [[ $x == old ]] && f=$P/work/before_reduce/mm6_dwa1.glb; $PY $S/one_shadow.py $f $l $D/one/$x$l.glb
$PY $S/film.py mm6_dwa1 sh${l}_${x}_${h%%:*} $D/one/$x$l.glb weapon=$P/work/before_reduce/mm6_dwa1_axe_opus.glb views=sf,ss,hs,dh shots=0:${PX[$l]} shadows=1 set=video.shadows=true set=video.model_shadow_quality=3 time=$h; done
echo "== S$l sun $h"; $PY $S/s3sheet.py mm6_dwa1 sh${l}_old_${h%%:*} sh${l}_new_${h%%:*} ${PX[$l]} 0 $P/review/reduce/shadow_S${l}_${h%%:*}.png; done; done
