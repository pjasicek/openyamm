#!/bin/bash
# run_cloth.sh [clips]: Standing first (the others begin and end in it), the rest side by side, then merged
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; [ $# = 0 ] && set -- Standing Walk2 Jog Sprint Attack Hit Fidget Death
for c in "$@"; do [ $c = Standing ] && $P/py cloth.py Standing > $P/work/logs/cloth_Standing.log 2>&1; done
for c in "$@"; do [ $c = Standing ] || $P/py cloth.py $c > $P/work/logs/cloth_$c.log 2>&1 & done; wait
$P/py cloth.py merge; cat $P/work/logs/cloth_*.log
