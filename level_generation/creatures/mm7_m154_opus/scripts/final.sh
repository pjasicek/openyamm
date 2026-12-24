#!/usr/bin/env bash
# final.sh <name>: after build.sh: cook, game shots and sheets, all gates, all STOP B pictures, at the same time
P=$(realpath "$(dirname "$0")/.."); n=$1; bash $P/scripts/candidate.sh > $P/work/logs/cand.log 2>&1 || { tail -5 $P/work/logs/cand.log; exit 1; }
{ bash $P/scripts/shoot.sh $n | grep exit; python3 $P/scripts/sheet.py $n $P/review/stop_b; } > $P/work/logs/shoot.txt 2>&1 &
bash $P/scripts/gates.sh > $P/work/logs/gates.txt 2>&1 &
bash $P/scripts/stop_b.sh > $P/work/logs/stop_b.txt 2>&1 &
wait; cat $P/work/logs/shoot.txt $P/work/logs/stop_b.txt
