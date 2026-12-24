#!/bin/bash
# one.sh <clip>.. : makes the clips side by side, tests them against the body and draws strips
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D"
for c in "$@"; do (T=3 CLIP_OUT=c_$c ./py clips.py $c > work/logs/c_$c.log 2>&1; T=3 ./py clash.py c_$c all > work/logs/k_$c.log 2>&1; T=2 ./py strip.py c_$c review/inputs/g_$c.png $c n=${N:-9} res=${RES:-220} views=${VIEWS:-front,right,tq} ${WALK:+walk=1} > /dev/null) & done; wait
for c in "$@"; do grep -v "pelvis from\|CLIPS\|loop gap" work/logs/c_$c.log | cut -c1-700; cut -c1-260 work/logs/k_$c.log; done
