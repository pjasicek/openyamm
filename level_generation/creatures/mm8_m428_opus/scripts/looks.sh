#!/usr/bin/env bash
# close pictures while modelling: looks.sh hh|lh|lf|sl|hem|wire ...  (into review/)
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; s() { $S/bl.sh shot.py "$@" > /dev/null; }
for k in "$@"; do case $k in
 hh) s $P/work/high.blend $P/review/hh.png views=front,tq,left,back res=900 at=0,-.02,1.60 size=.42 & ;;
 lh) s $P/work/low.blend $P/review/lh.png views=front,tq,left,130/5,back res=800 at=0,0,1.60 size=.40 & ;;
 lf) s $P/work/low.blend $P/review/lf.png views=front,tqr,left res=1000 at=0,-.1,1.635 size=.19 & ;;
 sl) s $P/work/high.blend $P/review/sl_high.png views=front,left,back res=900 at=.26,0,1.30 size=.52 & s $P/work/low.blend $P/review/sl_low.png views=front,left,back res=900 at=.26,0,1.30 size=.52 & ;;
 hem) s $P/work/low.blend $P/review/hem_low.png views=front,left,back res=900 at=0,0,.3 size=.95 & s $P/work/high.blend $P/review/hem_high.png views=front,left,back res=900 at=0,0,.3 size=.95 & ;;
 wire) s $P/work/low.blend $P/review/wire.png views=front,tqr,left,back res=1000 at=0,-.1,1.635 size=.22 wire=1 plain=1 objs=Skin,Eye.L,Eye.R & ;;
esac; done; wait
