#!/usr/bin/env bash
# round.sh <name> [build step ...]: build, cook, shoot, sheets (work/tmp/<name>_*.png)
P=$(realpath "$(dirname "$0")/.."); n=$1; shift; "$P/../opus_wave/heavy3.sh" 10 bash $P/scripts/build.sh "$@" 2>&1 | tail -3 && bash $P/scripts/candidate.sh | head -1 | cut -c1-120; grep "out\|LOD" $P/work/logs/lods.log | cut -c1-60; bash $P/scripts/shoot.sh $n | grep exit; python3 $P/scripts/sheet.py $n $P/work/tmp
