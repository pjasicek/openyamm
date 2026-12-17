#!/usr/bin/env bash
# Install rob_blooddrinker (coordinator 2026-12-11: "The user chose to keep the back wings. install rob_blooddrinker"),
# as the Titan grip install did: export/rob_blooddrinker.glb through tools/install_model.py --engine, the engine's
# actor-model validation, the composite row (work/row.json) published, the review viewer rebuilt from the engine copy,
# check_viewer on it and check_composite on rise_of_baa/viewer. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_blooddrinker_claude
mkdir -p "$p/work/install"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_blooddrinker.glb" --engine
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$p/work/install/validate_actor_models.log"
tail -3 "$p/work/install/validate_actor_models.log"
grep -q ", 0 refused" "$p/work/install/validate_actor_models.log"
python3 "$s/publish_row.py" blooddrinker
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" blooddrinker
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_blooddrinker_claude/review/viewer/index.html" 180 \
    > "$p/work/install/check_viewer_installed.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$p/work/install/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_install.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
sha256sum "$p/export/rob_blooddrinker.glb" "$repo/assets_source/engine/models/rob_blooddrinker.glb"
