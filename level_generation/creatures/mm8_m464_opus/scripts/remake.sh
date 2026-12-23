#!/bin/bash
# every shape step in order, then rig, clips and gates. remake.sh [first step]
P=$(cd "$(dirname "$0")/.." && pwd); export TMPDIR="$P/work/tmp"; go=${1:-body}; on=0
for s in body head suit boots garments hair low rig_mesh; do [ $s = $go ] && on=1; [ $on = 1 ] || continue; "$P/py" $s.py > "$P/work/logs/$s.log" 2>&1 || { echo "FAIL $s"; tail -4 "$P/work/logs/$s.log"; exit 1; }; done
tail -1 "$P/work/logs/low.log"
