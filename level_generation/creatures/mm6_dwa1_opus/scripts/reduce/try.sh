#!/usr/bin/env bash
# try.sh <tag> <budgets> <levels to film, e.g. 2,3> [film options]: build, film, numbers and sheets against the film "old"
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; S=$P/scripts/reduce; D=$P/work/reduce; t=$1; PY="$P/../claude_shared/gltf_venv/bin/python -B"
bash $S/build.sh $t $2 || exit 1
$PY $S/film.py mm6_dwa1 $t $D/cand/$t/mm6_dwa1.glb weapon=${AXE:-$P/work/before_reduce/mm6_dwa1_axe_opus.glb} levels=$3 ${@:4}
for l in ${3//,/ }; do $PY $S/cmp.py mm6_dwa1 old $t $l $D/film/$t/s$l.png; done
