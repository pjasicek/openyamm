#!/bin/bash
# clips, clay GLB, all gates and the films of the lead's tool in one go (after s5.sh): all_clips.sh [film]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4 TMPDIR=$P/work/tmp
python3 $P/scripts/clips2.py && python3 $P/scripts/folds.py fix | grep frames | cut -c1-190 && python3 $P/scripts/export_clay.py | grep -v channels || exit 1
bash $P/scripts/gates.sh & bash $P/scripts/see_through.sh & [ "$1" = film ] && { STEP=1 $O/leadh_film.sh mm8_m612 $P/export/clay.glb $P/work/film/blow Attack,Cast & STEP=2 $O/leadh_film.sh mm8_m612 $P/export/clay.glb $P/work/film/rest Walking,Hit,Death,Fidget & }
wait; echo CLIPSDONE
