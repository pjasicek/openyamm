#!/usr/bin/env bash
# Install the F3 forearm graft fix f3a (orchestrator 2026-12-12: "executioner f3a accepted ... install"), as
# rob_fallen_angel_claude/scripts/install_forearm_fix.sh does, priority heavy slot: export/rob_executioner.glb through
# tools/install_model.py --engine (its cook sidecar is kept; the scythe is unchanged and not reinstalled), winding on
# the installed copies, the engine's actor-model validation, the review viewer rebuilt, check_viewer and
# check_composite, then the Android cook of this model under the install lock and cook_models.py --verify.
# Validation and verify failures are logged, not fatal (another session's files may fail them); the install step is.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_executioner_claude
o=$p/work/install
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
lock=$repo/assets_source/.cook-cache/install.lock
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_executioner.glb" --engine \
    > "$o/install_f3.log" 2>&1 || { echo "install FAILED"; tail -5 "$o/install_f3.log"; exit 1; }
tail -3 "$o/install_f3.log"
python3 "$wind" "$repo/assets_source/engine/models/rob_executioner.glb"
python3 "$wind" "$repo/assets_dev/engine/models/rob_executioner.glb"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate_f3.log"
tail -2 "$o/validate_f3.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" executioner
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_executioner_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer_f3.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer_f3.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_f3.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_executioner.glb > "$o/cook_android_f3.log" 2>&1
tail -3 "$o/cook_android_f3.log"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_f3.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -8 "$o/cook_verify_f3.log"
sha256sum "$p/export/rob_executioner.glb" "$repo/assets_source/engine/models/rob_executioner.glb" \
    "$repo/assets_dev/engine/models/rob_executioner.glb" "$repo/assets_source/engine/models/rob_executioner.cook.yml"
echo INSTALL_F3_END
