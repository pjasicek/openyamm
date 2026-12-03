# Run from the repository root with the worker's existing lease in the environment.
set -eu
p=level_generation/creatures/mm8_m404_rework_codex
slot=output/xeen_model_remake/heavyslot.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$slot" 6 bash "$p/scripts/media.sh"
"$slot" 16 bash -ec 'p=$1
tools/run_creature_blender.sh "$p/scripts/gates.py" after || python3 "$p/scripts/verify_gates.py"
tools/run_creature_blender.sh "$p/scripts/intersections.py" before after' _ "$p"
"$slot" 6 bash "$p/scripts/regression.sh"
for run in 'candidate out' 'candidate in' 'native out' 'native in' 'candidate out 1' 'candidate out 3'; do
    "$slot" 6 python3 "$p/scripts/game.py" $run
done
"$slot" 6 python3 "$p/scripts/sheets.py"
