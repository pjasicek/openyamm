#!/usr/bin/env bash
# s_body.sh: the body and its clay pictures
P=$(dirname "$(dirname "$(realpath "$0")")")
bash $P/scripts/any.sh bash $P/scripts/steps.sh "body.py" "shot.py $P/work/body.blend $P/review/body.png views=front,tqr,left,back res=700 gloss=1" "shot.py $P/work/body.blend $P/review/body_head.png at=0,-.03,1.68 size=.36 views=front,tq,left res=700 gloss=1" "shot.py $P/work/body.blend $P/review/body_hand.png at=-.52,-.52,1.27 size=.3 views=front,tqr,left,back res=600 gloss=1"
tail -30 $P/work/logs/body_py.log
