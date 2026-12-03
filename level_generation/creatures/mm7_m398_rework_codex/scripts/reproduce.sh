#!/usr/bin/env bash
# Build, evaluate and capture the staged candidate even when its shared numeric gate fails.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p review/metrics work/tmp
scripts/build.sh > review/metrics/build.log 2>&1
status=0
scripts/check.sh > review/metrics/check.log 2>&1 || status=$?
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR=work/tmp
../../../output/xeen_model_remake/heavyslot.sh 4 python3 scripts/viewer.py --capture > review/metrics/capture.log 2>&1
scripts/gates.sh focused > review/metrics/focused.log 2>&1
export TMPDIR="$PWD/work/tmp"
../../../output/xeen_model_remake/heavyslot.sh 6 python3 scripts/game_capture.py
python3 scripts/review_report.py
exit "$status"
