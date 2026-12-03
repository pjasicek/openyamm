#!/usr/bin/env bash
set -u
p=level_generation/creatures/mm7_m406_rework_codex
repo=$PWD
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
h=output/xeen_model_remake/heavyslot.sh
# One heavy lease for the sequential four native tours, validation and browser review.
"$h" 6 bash -c '
p=level_generation/creatures/mm7_m406_rework_codex
export TMPDIR="$PWD/$p/work/tmp"
set -e
python3 "$p/scripts/finish.py" "$PWD/$p/work/final-motion.glb"
python3 "$p/scripts/update_motion.py"
python3 "$p/scripts/clearances.py" > "$p/review/gates/clearances.log"
python3 "$p/scripts/jerk.py" > "$p/review/gates/jerk.log"
bash "$p/scripts/gates.sh"
python3 "$p/scripts/stage.py" > "$p/work/stage.log" 2>&1
set +e
for version in candidate before; do
    for place in out in; do python3 "$p/scripts/game.py" "$version" "$place" || echo "FAILED game $version $place"; done
done
bash "$p/scripts/regression.sh" || echo "FAILED headless"
python3 "$p/scripts/clearances.py" "$PWD/$p/work/before_rework/mm7_m406.glb" > "$p/review/gates/clearances_before.log"
bash "$p/scripts/browser.sh" || echo "FAILED browser review"
'
cp --reflink=auto "$p/work/before_rework/mm7_m406.glb" "$p/work/lods/before.glb"
cp --reflink=auto "$p/export/mm7_m406.glb" "$p/work/lods/candidate.glb"
python3 level_generation/creatures/lod_repair_claude/scripts/lod_split.py "$p/review/lods" "$p/work/lods/"{before,candidate}.glb
bash "$p/scripts/blender.sh" lod_render
python3 level_generation/creatures/lod_repair_claude/scripts/lod_score.py "$p/review/lods" > "$p/review/lods/scores.tsv"
python3 "$p/scripts/sheets.py"
python3 "$p/scripts/compare.py" > "$p/review/gates/comparison.log"
