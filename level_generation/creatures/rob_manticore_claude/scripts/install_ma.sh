#!/usr/bin/env bash
# Install rob_manticore (coordinator 2026-12-11: wings grown to Maestro's size, the dark square fixed, "Then install
# rob_manticore.glb, update the bindings block and composite row, and run check_composite"), as the Eye's install:
# tools/install_model.py --engine, the engine's actor-model validation, the composite row (work/row.json) published,
# the review viewer rebuilt from the engine copy, check_viewer on it and check_composite on rise_of_baa/viewer.
# Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_manticore_claude
mkdir -p "$p/work/install" "$p/review/gates"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_manticore.glb" --engine
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$p/work/install/validate_actor_models.log"
tail -3 "$p/work/install/validate_actor_models.log"
grep -q ", 0 refused" "$p/work/install/validate_actor_models.log"
python3 "$s/publish_row.py" manticore
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" manticore
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_manticore_claude/review/viewer/index.html" 180 \
    > "$p/work/install/check_viewer_installed.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$p/work/install/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_install.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
sha256sum "$p/export/rob_manticore.glb" "$repo/assets_source/engine/models/rob_manticore.glb"
