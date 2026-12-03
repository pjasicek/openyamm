#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/job.sh 4 scripts/final_checks.sh >work/final-correction.log 2>&1
scripts/job.sh 16 scripts/blender_gates.sh >work/strict-correction.log 2>&1
scripts/job.sh 16 scripts/blender_gates.sh dense >work/final-dense.log 2>&1
python3 scripts/gate_review.py
for version in original v1 candidate; do
    scripts/job.sh 6 python3 scripts/regression.py "$version" >"work/game-$version.log" 2>&1
    scripts/job.sh 6 python3 scripts/regression.py "$version" distance >"work/distance-$version.log" 2>&1
done
scripts/job.sh 4 bash -ec '
   scripts/browser.sh node scripts/capture.mjs
   python3 scripts/sheets.py
   scripts/browser.sh node review/viewer/check_viewer.mjs >review/viewer_check.json
   python3 scripts/game_sheets.py
   python3 scripts/contracts.py'
