#!/usr/bin/env bash
S=$(dirname "$(realpath "$0")"); K=$S/../work; R=$S/../review
bash $S/steps.sh peek.py "shot.py $K/peek.blend $R/peek_body.png views=front,left,back,right res=760 | shot.py $K/peek.blend $R/peek_torso.png views=front,tq,tqr,btq zoom=torso res=760 | shot.py $K/peek.blend $R/peek_legs.png views=front,right,back,left zoom=legs res=700"
