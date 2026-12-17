#!/usr/bin/env bash
# Install the neck fix v16 (orchestrator 2026-12-12: "Archpriest v16 accepted ... Install word"), as the dwarf F4 and
# Prophet bracer installs: export/rob_archpriest.glb through tools/install_model.py --engine (the cook sidecar in
# assets_source stays), winding on the installed copies, actor-model validation, the review viewer rebuilt from the
# engine copy, check_viewer and check_composite, the Android cook of this model under the install lock, then
# cook_models.py --verify and stale_textures_of.py against the replaced v12's images (work/install_v16/old_png,
# from glb_images.py) to list this model's own stale cooked textures. Nothing is deleted here: the list goes to
# work/install_v16/stale_own.txt. Validation and verify results are reported, not fatal (other sessions' data).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_archpriest_claude
o=$p/work/install_v16
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
lock=$repo/assets_source/.cook-cache/install.lock
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
python3 "$wind" "$p/export/rob_archpriest.glb" | tail -1
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_archpriest.glb" --engine \
    > "$o/install.log" 2>&1 || { echo "install FAILED"; tail -5 "$o/install.log"; exit 1; }
tail -3 "$o/install.log"
cmp -s "$p/export/rob_archpriest.glb" "$repo/assets_source/engine/models/rob_archpriest.glb" || { echo "SOURCE DIFFERS"; exit 1; }
python3 "$wind" "$repo/assets_source/engine/models/rob_archpriest.glb" | tail -1
python3 "$wind" "$repo/assets_dev/engine/models/rob_archpriest.glb" | tail -1
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate.log"
echo "validation: $(grep -h '^Actor models' "$o/validate.log" | tail -1)"; tail -2 "$o/validate.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" archpriest > "$o/viewer.log" 2>&1
echo "viewer rebuild exit $?"; tail -1 "$o/viewer.log"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_archpriest_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_archpriest.glb > "$o/cook_android.log" 2>&1
echo "android cook exit $?"; tail -2 "$o/cook_android.log"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && w=0 || w=$?
echo "verify exit $w, unreferenced $(grep -c '^unreferenced' "$o/cook_verify.log")"
python3 "$c/rob_fallen_angel_claude/scripts/stale_textures_of.py" "$o/cook_verify.log" "$o/old_png" > "$o/stale_all.txt"
grep '^OWN' "$o/stale_all.txt" > "$o/stale_own.txt"
echo "own stale $(wc -l < "$o/stale_own.txt"), other $(grep -c '^OTHER' "$o/stale_all.txt")"
sha256sum "$p/export/rob_archpriest.glb" "$repo/assets_source/engine/models/rob_archpriest.glb" \
    "$repo/assets_source/engine/models/rob_archpriest.cook.yml" "$repo/assets_dev/engine/models/rob_archpriest.glb"
echo INSTALL_V16_END
