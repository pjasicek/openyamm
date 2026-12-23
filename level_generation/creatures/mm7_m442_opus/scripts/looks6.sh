#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# clay pictures of the detailed and the game mesh: whole figure, chest, sleeve, waist
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; J=()
for m in high low; do B=$P/work/$m.blend; R=$P/review/${m}; J+=("seq.py shot.py $B ${R}_body.png views=front,left,back,tq res=1000 + shot.py $B ${R}_chest.png views=front,tq,btq at=0,-.02,1.2 size=.52 res=1000 + shot.py $B ${R}_sleeve.png views=front,left,btq,tq at=.36,.0,1.0 size=.52 res=900 + shot.py $B ${R}_legs.png views=front,left,back,tqr at=0,0,.72 size=.72 res=900 + shot.py $B ${R}_head.png views=front,tq,left,back at=0,.03,1.47 size=.48 res=900"); done
J+=("seq.py shot.py $P/work/high.blend $P/review/high_boot.png views=front,tq,left at=.16,-.03,.24 size=.5 res=900"); $P/scripts/b.sh "${J[@]}" | grep -v "^--"
