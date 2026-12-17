#!/usr/bin/env bash
# Grip check: install the Titan with the closed fist round its sword (work/grip/fist_v12.glb; coordinator 2026-12-11
# "Titan: install"), as L8 installed it: export/rob_titan.glb and export/rob_titan_sword.glb through
# tools/install_model.py --engine, the engine's actor-model validation, the review viewer rebuilt from the engine copy,
# check_viewer on it and check_composite on rise_of_baa/viewer. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_titan_claude
cp -n "$p/export/rob_titan.glb" "$p/work/grip/rob_titan_export_before_grip.glb"
cp "$p/work/grip/fist_v12.glb" "$p/export/rob_titan.glb.tmp"
mv "$p/export/rob_titan.glb.tmp" "$p/export/rob_titan.glb"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_titan.glb" --engine
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_titan_sword.glb" --engine
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$p/work/grip/validate_actor_models.log"
tail -3 "$p/work/grip/validate_actor_models.log"
grep -q ", 0 refused" "$p/work/grip/validate_actor_models.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" titan
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_titan_claude/review/viewer/index.html" 180 \
    > "$p/work/grip/check_viewer_installed.json" 2>&1
echo "viewer exit $? $(grep -E '"switched"|"failed"' "$p/work/grip/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/work/grip/check_composite.json" 2>&1
echo "composite exit $?"
sha256sum "$p/export/rob_titan.glb" "$repo/assets_source/engine/models/rob_titan.glb" "$p/export/rob_titan_sword.glb" \
    "$repo/assets_source/engine/models/rob_titan_sword.glb"
