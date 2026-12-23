#!/usr/bin/env bash
# Clay looks at work/rigged.blend: whole body, head, hands and fist, legs.
D=$(dirname "$(realpath "$0")"); W=$D/../work; V=$D/../review
"$D/r.sh" 4 shot.py $W/rigged.blend $V/low_body.png views=front,tq,left,back res=1200 > /dev/null &
"$D/r.sh" 4 shot.py $W/rigged.blend $V/low_head.png views=front,tq,left,back,20/40 zoom=head size=.38 res=800 > /dev/null &
"$D/r.sh" 4 cull.py $V/x_fist_grey.png Attack:18:-90/10:-.60,-.07,.86:.2 Attack:18:0/0:-.60,-.07,.86:.2 Attack:18:60/10:-.60,-.07,.86:.2 Attack:18:0/-60:-.60,-.07,.86:.2 Attack:0:-90/0:-.60,-.07,.86:.24 Attack:0:-20/0:-.60,-.07,.86:.24 > /dev/null &
wait
( "$D/r.sh" 4 shot.py $W/rigged.blend $V/x_tip.png views=-90/0,-90/-50,0/0,20/40 at=-.555,-.08,.83 size=.13 res=640 > /dev/null )
