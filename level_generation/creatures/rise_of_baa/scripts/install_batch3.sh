#!/usr/bin/env bash
# Lane L8 batch 3: install reviewed T families (the T route is approved), then the engine's actor-model validation,
# the composite row (publish + installed), the viewer from the engine copy, check_viewer, the draft binding, the
# README note and check_composite. Stops at the first failure.
# usage: install_batch3.sh <family> [...]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
"$s/heavyslot.sh" 8 bash "$s/install_t_batch.sh" "$@"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$c/rise_of_baa/work_l8_validate_actor_models.log"
cat "$c/rise_of_baa/work_l8_validate_actor_models.log"
grep -q ", 0 refused" "$c/rise_of_baa/work_l8_validate_actor_models.log"
python3 "$s/publish_row.py" "$@"
python3 "$s/mark_installed.py" installed "$@"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" "$@"
for f in "$@"; do
  node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/index.html" 180 > "$c/rob_${f}_claude/work/check_viewer_installed.json" 2>&1
  echo "viewer $f exit $? $(grep -E '"switched"|"failed"' "$c/rob_${f}_claude/work/check_viewer_installed.json" | tr -d '\n ')"
done
python3 "$s/bindings_l8.py" "$@"
python3 "$s/readme_install_note.py" "$@"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 > "$c/rise_of_baa/work_l8_check_composite.json" 2>&1
echo "composite exit $?"
