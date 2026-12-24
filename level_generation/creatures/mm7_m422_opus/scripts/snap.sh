#!/usr/bin/env bash
# snap.sh <npz name>: the four pictures used while modelling (whole figure, head, neck from round, hands) -> work/tmp/s_<name>_{all,head,neck,hand}.png
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; n=$1; T=$P/work/tmp/s_$n
$V $P/scripts/look.py $n ${T}_all.png views=front,tq,left,back at=0,0,.85 size=1.85 res=560 + $n ${T}_head.png views=front,tq,left at=0,-.05,1.52 size=.34 res=620 + $n ${T}_neck.png views=0/20,60/30,120/30,180/35 at=0,-.02,1.36 size=.55 res=560 + $n ${T}_hand.png views=front,50/0,left,-90/0 at=-.50,0,.86 size=.34 res=520 objs=Hand,Nails,Cuff,Top,SleeveIn
