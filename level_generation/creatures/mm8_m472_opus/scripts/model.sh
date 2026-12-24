#!/bin/bash
# the whole model from the body to the game mesh, with two clay sheets in work/tmp (h1: head, c1: plate)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; S=$P/scripts; T=$P/work/tmp
bash $S/any.sh bash $S/steps.sh "cuirass.py | head.py" "robe.py" "hair.py" "low.py" "peek.py low" "shot.py $P/work/peek.blend $T/h1.png at=0,-.02,1.53 size=.46 views=front,tqr,left,btq,back,top res=640 | shot.py $P/work/peek.blend $T/c1.png at=0,0,1.24 size=.62 views=front,tqr,left,btq,back res=700 gloss=1" | grep -E "LOW|unfold Hair|->|rror" | cut -c1-600
