#!/usr/bin/env bash
# look.sh <tag> [film.py options]: films candidate <tag> and compares the filmed levels with the old ones -> work/reduce/sheets/<tag>_L<level>.png (levels=3,2 films only these)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; t=$1; shift; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; O=$P/work/reduce/cand/$t; [[ -e $O/mm7_m410_dagger_opus.glb ]] || cp $P/work/reduce/mm7_m410_dagger_opus.glb $O/
bash $P/scripts/reduce/f.sh $t $O "$@" > $P/work/reduce/film_$t.log 2>&1; tail -2 $P/work/reduce/film_$t.log; L="3 2 1"; for a in "$@"; do case $a in levels=*) L=${a#levels=}; L=${L//,/ };; esac; done
for l in $L; do $PY $P/scripts/reduce/cmp.py mm7_m410 old $t $l $P/work/reduce/sheets/${t}_L$l.png; done
