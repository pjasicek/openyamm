#!/usr/bin/env bash
# many.sh <name>...: far.sh for several plans side by side, on the bench server where it has a free slot, else here
P=$(realpath "$(dirname "$0")/../.."); W=$P/../opus_wave
for n in "$@"; do ( CAP=6 $W/on_server.sh bash $P/scripts/reduce/far.sh $n $P/work/reduce/$n/plan.json; c=$?; [[ $c == 75 ]] && $W/heavy3.sh 5 bash $P/scripts/reduce/far.sh $n $P/work/reduce/$n/plan.json ) > $P/work/reduce/$n.out 2>&1 & done; wait; for n in "$@"; do echo "== $n"; grep -v BUILT $P/work/reduce/$n.out | cut -c1-160; done
