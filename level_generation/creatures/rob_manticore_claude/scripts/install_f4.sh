#!/usr/bin/env bash
# Install the F4 whisker fix (orchestrator 2026-12-12: "Manticore: install word"), as the dwarf's F4 fix was
# installed, in ordinary heavy slots: export/rob_manticore.glb through tools/install_model.py
# --engine (cook sidecar kept), the engine's actor-model validation, the review viewer rebuilt from the engine copy,
# check_viewer and check_composite, then the Android cook of this model under the install lock and
# cook_models.py --verify. Logs in work/install_f4/. The validation runs the shared build: its result is reported, not
# a stop (another session's edits may break it).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_manticore_claude
o=$p/work/install_f4
lock=$repo/assets_source/.cook-cache/install.lock
# ordinary slot: the Summoner pets go first (orchestrator 2026-12-12)
mkdir -p "$o"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_before.log" 2>&1
echo "verify before: $(tail -1 "$o/cook_verify_before.log")"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/rob_manticore.glb" | tail -1
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_manticore.glb" --engine > "$o/install.log" 2>&1
echo "install exit $?"; tail -3 "$o/install.log"
cmp -s "$p/export/rob_manticore.glb" "$repo/assets_source/engine/models/rob_manticore.glb" || { echo "SOURCE DIFFERS"; exit 1; }
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate.log"
echo "validation: $(grep -h '^Actor models' "$o/validate.log" | tail -1)"; tail -2 "$o/validate.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" manticore > "$o/viewer.log" 2>&1
echo "viewer rebuild exit $?"; tail -1 "$o/viewer.log"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_manticore_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_manticore.glb > "$o/cook_android.log" 2>&1
echo "android cook exit $?"; tail -3 "$o/cook_android.log"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -5 "$o/cook_verify.log"
sha256sum "$p/export/rob_manticore.glb" "$repo/assets_source/engine/models/rob_manticore.glb" \
    "$repo/assets_source/engine/models/rob_manticore.cook.yml" "$repo/assets_dev/engine/models/rob_manticore.glb"
