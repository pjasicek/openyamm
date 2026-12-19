#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$s/../work"
if [[ $# == 0 ]]; then
    set -- Standing Walking Jog Attack Strike Cast Hit Fidget Death Dead
fi
"$root/tools/heavy.sh" 6 python3 -B "$s/motion.py" "$@"
"$root/tools/heavy.sh" 6 python3 -B "$s/candidate.py" prepare
bash "$s/rebuild.sh" relax "$@"
bash "$s/rebuild.sh" seat_motion "$@"
"$root/tools/heavy.sh" 6 python3 -B "$s/candidate.py"
bash "$s/rebuild.sh" contacts 1 "$@"
