# Run from the repository root. Start from the completed LOD, hand and floor fit in export/.
set -eu
p=level_generation/creatures/mm8_m404_rework_codex
slot=output/xeen_model_remake/heavyslot.sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$slot" 16 tools/run_creature_blender.sh "$p/scripts/recoil.py"
"$slot" 6 bash -ec 'p=$1
python3 "$p/scripts/recoil_apply.py"
python3 "$p/scripts/fidget.py"
bash "$p/scripts/audit.sh" after
python3 "$p/scripts/stage.py" candidate
python3 "$p/scripts/contracts.py"
python3 "$p/scripts/look.py"
python3 "$p/scripts/viewer.py"
python3 "$p/scripts/study.py"
python3 "$p/scripts/surface.py"
python3 "$p/scripts/silhouettes.py"
python3 "$p/scripts/dense.py"' _ "$p"
"$slot" 16 bash -ec 'p=$1
tools/run_creature_blender.sh "$p/scripts/gates.py" after || python3 "$p/scripts/verify_gates.py"
tools/run_creature_blender.sh "$p/scripts/intersections.py" after' _ "$p"
"$slot" 6 bash "$p/scripts/media.sh"
"$slot" 6 bash "$p/scripts/regression.sh"
for run in 'native out' 'native in' 'candidate out' 'candidate in' 'candidate out 1' 'candidate out 3'; do
    "$slot" 6 python3 "$p/scripts/game.py" $run
done
"$slot" 6 bash -ec 'p=$1
python3 "$p/scripts/sheets.py"
python3 "$p/scripts/release.py"
python3 "$p/scripts/measurements.py"
python3 "$p/scripts/playback.py"
python3 "$p/scripts/contracts.py"
python3 "$p/scripts/report.py"' _ "$p"
