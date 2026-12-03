#!/usr/bin/env bash
# Run once inside output/xeen_model_remake/heavyslot.sh 6.
set -eu
p=level_generation/creatures/mm7_m406_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -u "$p/scripts/head_bob_fix.py" "$p/work/before-head-bob.glb" "$p/work/revised-head-bob.glb" > "$p/review/head_bob/fix.log"
python3 "$p/scripts/head_bob_check.py" > "$p/review/head_bob/check.log"
python3 "$p/scripts/head_bob_review.py" --revised "$p/work/revised-head-bob.glb" > "$p/review/head_bob/summary.log"
node "$p/scripts/head_bob_frames.mjs" > "$p/review/head_bob/frames.log"
python3 "$p/scripts/head_bob_movie.py"
python3 "$p/scripts/clearances.py" "$p/work/revised-head-bob.glb" "$p/review/head_bob/clearances.json" > "$p/review/head_bob/clearances.log"
