#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# q.sh <steps...>: the given steps, then the usual close-ups of the game mesh from the server
D=$(dirname "$(realpath "$0")"); "$D/chain.sh" 8 "$@" || exit 1
"$D/srv.sh" low "low_f at=0,-.06,1.66 size=.27 res=900 views=front,tq,left" "low_hair at=0,.05,1.72 size=.62 res=900 views=left,btq,back" "lh at=-.665,-.07,.90 size=.24 res=800 views=-90/0,-60/20,180/0,-120/30" "low_arm at=-.42,0,1.22 size=.70 res=800 views=front,-60/0,back,-35/5" "low_scab at=.30,.05,.85 size=.80 res=800 views=left,back,tq"; echo QDONE
