set -eu
p=level_generation/creatures/mm8_m404_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for side in before after; do
    tools/run_creature_blender.sh "$p/scripts/gates.py" "$side" || test -s "$p/review/$side/body-gates/gates.json"
done
