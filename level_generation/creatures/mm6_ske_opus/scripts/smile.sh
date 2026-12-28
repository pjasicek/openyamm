#!/usr/bin/env bash
# smile.sh <out png>: head beside the sprite's at sprite size and large
S="$(cd "$(dirname "$0")" && pwd)"; i=0
for v in 0:3 45:3 90:3 180:3; do "$S/clay.sh" work/tmp/smile/v$i.png s_skull,s_spine which=${W:-low} skip=Lumbar,Chest,Pad.low view=$v size=.27 res=1080 at=0,-.10,1.42 asp=1.05 & i=$((i+1)); done; wait
python3 "$S/smile.py" "$1"
