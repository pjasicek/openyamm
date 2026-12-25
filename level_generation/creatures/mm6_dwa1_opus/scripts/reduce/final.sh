#!/usr/bin/env bash
# final.sh <tag> <triangle lists>: the candidate from finished triangle lists with new far textures and the lighter LOD0 -> work/reduce/mm6_dwa1.glb; then films (all views, the repaired arm) and numbers against "old"
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; S=$P/scripts/reduce; D=$P/work/reduce; t=$1; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; A=$D/mm6_dwa1_axe_opus.glb
FROM=$2 bash $S/build.sh $t "" || exit 1
$PY $S/lod0_swap.py $D/cand/$t/mm6_dwa1.glb $D/lod0/L0.npz tris_10600 $D/mm6_dwa1.glb
$PY $S/film.py mm6_dwa1 $t $D/mm6_dwa1.glb weapon=$A levels=1,2,3
for l in 1 2 3; do $PY $S/cmp.py mm6_dwa1 old $t $l $D/film/$t/s$l.png; done
$PY $S/film.py mm6_dwa1 ${t}_arm $D/mm6_dwa1.glb weapon=$A levels=1,2,3 group=arm
