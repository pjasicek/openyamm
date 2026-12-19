#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run() { "$heavy" 4 python3 "$s/$1.py" "${@:2}"; }
run reduce5 1 again "$@"
run sequence6
bash "$s/library6.sh"
run catalog6
run select6 3 23.6 3 1.4
run select6 2 23.6 3 1.4
