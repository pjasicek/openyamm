#!/usr/bin/env bash
# rd.sh <config> <source> <level> <totals>: rd.py in one heavy slot
H=$(cd "$(dirname "$0")" && pwd); C=$H/../../..; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; $C/opus_wave/heavy3.sh 8 $C/lod_repair_claude/venv/bin/python -u -B $H/rd.py $H/$1.json "${@:2}" 2>&1 | grep -v Warning
