#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
slot=../../../output/xeen_model_remake/heavyslot.sh
if [[ ${1:-} != film ]]; then scripts/reproduce.sh; fi
for revision in shipping round1 final; do "$slot" 4 python3 scripts/sole_trajectory.py "$revision"; done
for revision in final shipping; do
    for tier in A B C; do
        for role in Jog Sprint; do
            "$slot" 6 python3 scripts/locomotion_capture.py "$revision" "$tier" "$role"
        done
    done
done
"$slot" 4 python3 scripts/locomotion_result.py
"$slot" 4 python3 scripts/verify_review2.py
