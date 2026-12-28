#!/bin/bash
# the film pictures of STOP A -> review/stopA/ : three side by side
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; O=review/stopA; s() { local n=$1 c=$2; shift 2; $P/py strip.py clips $O/$n.png $c cols=8 cull=1 "$@"; }
s 4_attack_all Attack n=16 views=tq,-90:0 res=380 size=2.7 z=1.2 wh=1 &
s 5_blow_from_victim Attack frames=22-37 step=1 views=victim res=460 size=2.6 z=1.2 wh=.9 persp=2.6 &
s 5_blow_side_and_above Attack frames=22-37 step=1 views=-90:0,0:75 res=420 size=2.9 z=1.1 wh=1.1 & wait
for v in victim -90:0 0:89; do $P/py strip.py clips work/tmp/path_${v//[:]/_}.png Attack frames=36-36 step=1 from=0 trace=1 views=$v res=900 size=3.9 z=1.3 wh=1 cull=1 & done; wait
s 4_gaits Walk2,Jog,Sprint n=8 views=-90:0,tq res=360 size=2.2 z=.98 wh=.9 &
s 4_death Death step=3 views=-90:12,tq res=380 size=3.0 z=.75 wh=1.15 &
s 4_hit_fidget Hit,Fidget n=16 views=tq res=360 size=2.2 z=1.0 wh=.85 & wait
s 4_standing Standing n=8 views=victim,tq res=360 size=2.1 z=1.0 wh=.85 &
$P/py strip.py aud $O/7_audition.png CutA,CutB,CutC,CutOld n=12 cols=12 cull=1 views=victim,-90:0 res=330 size=2.9 z=1.15 wh=.9 & wait
echo STRIPS
