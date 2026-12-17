#!/usr/bin/env bash
# Install the forearm graft fix (orchestrator 2026-12-12: "install rob_fallen_angel"), as install_fa.sh did, with the
# priority heavy slot: export/rob_fallen_angel.glb through tools/install_model.py --engine (cook sidecar kept), the
# engine's actor-model validation (0 refused), the review viewer rebuilt from the engine copy, check_viewer and
# check_composite, then the Android cook of this model under the install lock and cook_models.py --verify.
# Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_fallen_angel_claude
o=$p/work/install
lock=$repo/assets_source/.cook-cache/install.lock
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_fallen_angel.glb" --engine \
    > "$o/install_forearm.log" 2>&1
tail -3 "$o/install_forearm.log"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate_forearm.log"
tail -2 "$o/validate_forearm.log"
grep -q ", 0 refused" "$o/validate_forearm.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" fallen_angel
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_fallen_angel_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer_forearm.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer_forearm.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_forearm.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_fallen_angel.glb > "$o/cook_android_forearm.log" 2>&1
tail -3 "$o/cook_android_forearm.log"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_forearm.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -3 "$o/cook_verify_forearm.log"
sha256sum "$p/export/rob_fallen_angel.glb" "$repo/assets_source/engine/models/rob_fallen_angel.glb" \
    "$repo/assets_source/engine/models/rob_fallen_angel.cook.yml"
