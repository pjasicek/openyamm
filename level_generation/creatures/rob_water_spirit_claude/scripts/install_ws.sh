#!/usr/bin/env bash
# Install the Water spirit (coordinator 2026-12-11: fluke grown, "Then install all three files, publish the composite
# rows, run check_composite and the all-worlds validation through rise_of_baa/scripts/validate_after_build.sh"): the
# three exports through tools/install_model.py --engine, the composite row (work/row.json, a model per tier)
# published, the review viewer rebuilt from the engine copies, check_viewer on it, check_composite on rise_of_baa/viewer
# and the all-worlds actor-model validation. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_water_spirit_claude
mkdir -p "$p/work/install" "$p/review/gates"
for t in a b c; do
  "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_water_spirit_$t.glb" --engine
done
python3 "$s/publish_row.py" water_spirit
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" water_spirit
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_water_spirit_claude/review/viewer/index.html" 180 \
    > "$p/work/install/check_viewer_installed.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$p/work/install/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_install.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
bash "$s/validate_after_build.sh" "$p/work/install/validate_actor_models.log"
tail -3 "$p/work/install/validate_actor_models.log"
grep -q ", 0 refused" "$p/work/install/validate_actor_models.log"
for t in a b c; do
  sha256sum "$p/export/rob_water_spirit_$t.glb" "$repo/assets_source/engine/models/rob_water_spirit_$t.glb"
done
