#!/usr/bin/env bash
# Install r7 (orchestrator 2026-12-12: "wolf raider r7 ... install word", priority heavy slot), as
# rob_dwarf_claude/scripts/install_f4.sh: export/rob_wolf_raider.glb through tools/install_model.py --engine (cook
# sidecar kept; the scimitar is unchanged and not reinstalled), winding on the installed copies, the all-worlds actor
# validation, the review viewer rebuilt from the engine copy, check_viewer and check_composite, the Android cook of
# this model under the install lock, the replaced r6's own stale cooked textures removed (desktop and Android; those
# no other cooked model references; list in work/install_r7/stale_textures.txt), cook_models.py --verify. Logs in
# work/install_r7/. Validation and verify results are reported, not a stop (another session's files may fail them).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_wolf_raider_claude
o=$p/work/install_r7
lock=$repo/assets_source/.cook-cache/install.lock
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
python3 "$p/scripts/cooked_uris.py" list "$repo/assets_dev/engine/models/rob_wolf_raider.glb" > "$o/old_uris.txt"
echo "old cooked textures: $(wc -l < "$o/old_uris.txt")"
python3 "$wind" "$p/export/rob_wolf_raider.glb" | tail -1
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_wolf_raider.glb" --engine > "$o/install.log" 2>&1
echo "install exit $?"; tail -3 "$o/install.log"
cmp -s "$p/export/rob_wolf_raider.glb" "$repo/assets_source/engine/models/rob_wolf_raider.glb" || { echo "SOURCE DIFFERS"; exit 1; }
python3 "$wind" "$repo/assets_source/engine/models/rob_wolf_raider.glb" | tail -1
python3 "$wind" "$repo/assets_dev/engine/models/rob_wolf_raider.glb" | tail -1
"$s/heavyslot.sh" 6 bash "$s/validate_after_build.sh" "$o/validate.log"
echo "validation: $(grep -h '^Actor models' "$o/validate.log" | tail -1)"; tail -2 "$o/validate.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" wolf_raider > "$o/viewer.log" 2>&1
echo "viewer rebuild exit $?"; tail -1 "$o/viewer.log"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_wolf_raider_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_wolf_raider.glb > "$o/cook_android.log" 2>&1
echo "android cook exit $?"; tail -2 "$o/cook_android.log"
python3 "$p/scripts/cooked_uris.py" stale "$o/old_uris.txt" "$repo/assets_dev/engine/models/rob_wolf_raider.glb" \
    "$repo/assets_dev" > "$o/stale_rel.txt"
: > "$o/stale_textures.txt"
while read -r rel; do
    for root in "$repo/assets_dev" "$repo/assets_cooked/android"; do
        if [ -f "$root/$rel" ]; then
            echo "$root/$rel" >> "$o/stale_textures.txt"
            rm -f "$root/$rel"
        fi
    done
done < "$o/stale_rel.txt"
echo "stale removed: $(wc -l < "$o/stale_textures.txt") files ($(wc -l < "$o/stale_rel.txt") textures)"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -1 "$o/cook_verify.log"
echo "verify lines naming this model's textures: $(grep -c -F -f "$o/stale_rel.txt" "$o/cook_verify.log" 2>/dev/null)"
sha256sum "$p/export/rob_wolf_raider.glb" "$repo/assets_source/engine/models/rob_wolf_raider.glb" \
    "$repo/assets_source/engine/models/rob_wolf_raider.cook.yml" "$repo/assets_dev/engine/models/rob_wolf_raider.glb"
echo INSTALL_R7_END
