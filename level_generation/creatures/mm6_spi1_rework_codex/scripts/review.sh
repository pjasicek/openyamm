#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project/../../.."
export TMPDIR="$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for side in before after; do tools/heavy.sh 6 python3 "$project/scripts/game.py" "$side"; done
bash "$project/scripts/evidence.sh" > "$project/review/logs/evidence.log" 2>&1
python3 "$project/scripts/media.py"
python3 "$project/scripts/game_rates.py"
python3 "$project/scripts/report.py"
