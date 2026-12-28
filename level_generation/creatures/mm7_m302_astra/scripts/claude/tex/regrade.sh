#!/usr/bin/env bash
# regrade.sh: body and head graded again, GLBs, head board and the cap beside its tail
T=$(dirname "$(realpath "$0")"); P=$(realpath $T/../../..); set -e
bash $T/tune.sh "Body Head" head body; python3 -B $T/spot_cap.py $P/work/tmp/spot_cap.jpg
