#!/usr/bin/env bash
# Game shots of the torn costume, one after the other: outfit_shoot.sh <run> <ingame.py options ...>   (LOD0 always)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; n=$1; shift; export TMPDIR=$P/work/tmp MOUNT=${MOUNT:-$P/work/outfit/cand/cooked}
python3 -B $P/scripts/ingame.py $P $n --world mm7 --ids 307,308,309 --cand --lod 0 "$@" 2>&1 | tail -2 | cut -c1-250; grep -h "load failed" $P/review/ingame/$n/game.log
