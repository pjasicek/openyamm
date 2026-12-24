#!/bin/bash
# all clips side by side -> work/clips.npz; numbers in work/logs/c_*.log, mesh test in k_*.log
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D"; A="Standing Walk2 Walking Jog2 Sprint Attack Hit Fidget Death"
T=3 CLIP_OUT=c_Standing ./py clips.py Standing > work/logs/c_Standing.log 2>&1   # first: the cloth at rest the one-shots start from
for c in ${@:-$A}; do (T=3 CLIP_OUT=c_$c ./py clips.py $c > work/logs/c_$c.log 2>&1; T=3 ./py clash.py c_$c all > work/logs/k_$c.log 2>&1) & done; wait
./py merge.py $A; cat work/logs/k_*.log | grep "deep\|Error"
