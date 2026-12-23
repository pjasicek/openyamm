#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# the pictures of the second report: review/round2_*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; T=$P/work/tmp; L=$P/work/low.blend; H=$P/work/high.blend; A=0/3,-45/3,-90/3,-135/3
$P/scripts/b.sh "seq.py film.py $T/r_game.png views Standing 0 0,-45,-90,-135 .87 1.9 + shot.py $H $T/r_high.png views=$A at=0,0,.87 size=1.9 res=900 + heads.py $H $T/r_hh.png views=0/0,-45/0,-90/0,-180/0 at=0,-.02,1.5 size=.44 res=900 + heads.py $L $T/r_hl.png views=0/0,-45/0,-90/0,-180/0 at=0,-.02,1.5 size=.44 res=900 + film.py $T/r_s0.png sleeves Standing 0 .62 + film.py $T/r_s1.png sleeves Attack 27 .62" \
 "seq.py shot.py $H $T/r_sh.png views=0/0,-40/5,-100/5,-180/0 at=-.36,0,1.0 size=.5 res=900 + shot.py $L $T/r_sl.png views=0/0,-40/5,-100/5,-180/0 at=-.36,0,1.0 size=.5 res=900 + film.py $T/r_ss.png at Standing B_R_ForearmTwist 0 .55 + film.py $T/r_att.png hand Attack R 0,10,19,22,24,26,27,29,33,46" | grep -E "rror|-> 1$"
python3 $P/scripts/round2.py
