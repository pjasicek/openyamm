#!/bin/bash
# shapes from a step on, rig, clips, gates, stretch: one call for the server. redo.sh [first step]
P=$(cd "$(dirname "$0")/.." && pwd); export T=6; bash "$P/scripts/remake.sh" ${1:-boots} || exit 1
STEPS=" " HIP=hip bash "$P/scripts/round.sh"; cat "$P/work/logs/gates.out" | cut -c1-330; "$P/py" stretch.py | grep -E "Jacket|Head|Hair|Sleeve|Trousers|Top"
