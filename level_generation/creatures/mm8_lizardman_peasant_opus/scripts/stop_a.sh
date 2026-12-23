#!/usr/bin/env bash
# stop_a.sh: the pictures of STOP A: clay turnarounds beside the masters, heads, both hands
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); B=$P/scripts/bl.sh; R=$P/review; T=$P/work/stop_a; mkdir -p $T; H=hide=SkinPlain,HeadPlain
for f in high low; do $B 6 shot.py $P/work/$f.blend $T/$f.png views=front,left,back,tq res=900 color=SINGLE $H & $B 6 shot.py $P/work/$f.blend $T/${f}_head.png zoom=head views=front,tq,left res=900 size=.62 $H & done
for s in L R; do x=.43; [[ $s == R ]] && x=-.43; $B 6 shot.py $P/work/low.blend $T/hand_$s.png at=$x,-.02,.80 size=.30 views=front,left,back,right res=700 & done; wait
$P/../claude_shared/gltf_venv/bin/python $P/scripts/stop_a.py
$B 6 shot.py $P/work/low.blend $P/review/f1_feet.png at=.23,0,.27 size=.62 views=front,left,back,top res=800; $B 6 shot.py $P/work/high.blend $P/review/f1_feet_high.png at=.23,0,.27 size=.62 views=front,left,back,top res=800 $H
