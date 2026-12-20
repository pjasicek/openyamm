#!/usr/bin/env bash
# Offline rebuild only. The paid uploads, their corner arrays and the stage 2 snapshot remain frozen.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
if [[ "${1:-}" != review ]]; then
    "$R/tools/heavy.sh" 4 python3 -B "$S/paint.py"
fi
bash "$S/review3.sh"
"$R/tools/heavy.sh" 4 python3 -B "$S/seams.py"
for step in materials studio
do
    "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" "level_generation/creatures/mm7_m322_astra/scripts/$step.py"
done
python3 -B "$S/swatches.py"
