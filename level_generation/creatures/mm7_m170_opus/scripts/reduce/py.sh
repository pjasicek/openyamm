#!/usr/bin/env bash
# py.sh <script> <args>: a script of this folder in one heavy slot
H=$(cd "$(dirname "$0")" && pwd); C=$H/../../..; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; exec $C/opus_wave/heavy3.sh ${GB:-8} $C/lod_repair_claude/venv/bin/python -u -B $H/$1 "${@:2}"
