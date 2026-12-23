#!/bin/bash
# walk, run and the deaths in one sheet: review/m_loco_death.png
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; export RES=260; F=$S/scripts/film.sh
bash $F Walking 90/0 m_walk.png 2.2 0 .17 .33 .5 .67 .83 1.0 1.17 & a=$!; bash $F Running 90/0 m_run.png 2.2 0 .1 .2 .3 .4 .5 .6 .7 & b=$!; wait $a $b
bash $F Death 60/8 m_death.png 2.8 0 .2 .4 .6 .8 1.0 1.2 1.6 & a=$!; bash $F Death_b 60/8 m_die1.png 2.8 0 .1 .2 .3 .5 .8 1.1 1.4 & b=$!; bash $F Death_c 60/8 m_king.png 2.8 0 .3 .6 .9 1.2 1.5 1.8 2.1 & wait $a $b $!
python3 $S/scripts/stack.py $S/review/m_loco_death.png $S/review/m_walk.png $S/review/m_run.png $S/review/m_death.png $S/review/m_die1.png $S/review/m_king.png
