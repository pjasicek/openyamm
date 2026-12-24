#!/usr/bin/env bash
# the game mesh in clay: whole body, trunk, legs, head
S=$(dirname "$(realpath "$0")"); K=$S/../work; R=$S/../review; F=${1:-low}
bash $S/steps.sh "shot.py $K/$F.blend $R/${F}_body.png views=front,left,back,right res=900 | shot.py $K/$F.blend $R/${F}_torso.png views=front,tq,back,left zoom=torso res=760" "shot.py $K/$F.blend $R/${F}_legs.png views=front,right,back,left zoom=legs res=700 | shot.py $K/$F.blend $R/${F}_head.png views=front,tqr,left,back size=.62 at=0,-.03,1.55 res=760"
