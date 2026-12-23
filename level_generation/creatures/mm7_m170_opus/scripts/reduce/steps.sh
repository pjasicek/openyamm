#!/usr/bin/env bash
# steps.sh <source> <level> <step>...: several steps side by side (step.py), one heavy slot
D=$(cd "$(dirname "$0")" && pwd); P=$(cd "$D/../.." && pwd); s=$1; l=$2; shift 2; mkdir -p $P/work/reduce/cand
for n in "$@"; do python3 -B $D/step.py $s $l $n $P/work/reduce/cand/$n.glb & p+=($!); done; for x in ${p[@]}; do wait $x || exit 1; done
