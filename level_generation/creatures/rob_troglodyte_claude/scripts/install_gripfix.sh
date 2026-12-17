#!/usr/bin/env bash
# Install the grip fix candidate (orchestrator 2026-12-12: "install rob_troglodyte (the grip fix you built, sha256
# 1f4d6f55...)"), modelled on rob_dwarf_claude/scripts/install_f4.sh, with the priority heavy slot: the texture URIs of
# the cooked copy recorded first, export/rob_troglodyte.glb through tools/install_model.py --engine (cook sidecar kept;
# the spear is unchanged and not reinstalled), winding on the source and runtime copies, the actor-model validation
# (validate_after_build.sh; its result is reported, not a stop), the review viewer rebuilt from the engine copy,
# check_viewer and check_composite, the Android cook of this model under the install lock, the stale texture list
# (scripts/stale_textures.py; removed by this script) and cook_models.py --verify. Logs in work/install_gripfix/.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_troglodyte_claude
o=$p/work/install_gripfix
lock=$repo/assets_source/.cook-cache/install.lock
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
python3 "$p/scripts/cooked_uris.py" "$repo/assets_dev/engine/models/rob_troglodyte.glb" > "$o/old_uris.txt"
echo "old cooked URIs: $(wc -l < "$o/old_uris.txt")"
python3 "$wind" "$p/export/rob_troglodyte.glb" | tail -1
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_troglodyte.glb" --engine > "$o/install.log" 2>&1
echo "install exit $?"; tail -3 "$o/install.log"
cmp -s "$p/export/rob_troglodyte.glb" "$repo/assets_source/engine/models/rob_troglodyte.glb" \
    || { echo "SOURCE DIFFERS"; exit 1; }
echo "export == assets_source"
python3 "$wind" "$repo/assets_source/engine/models/rob_troglodyte.glb" | tail -1
python3 "$wind" "$repo/assets_dev/engine/models/rob_troglodyte.glb" | tail -1
python3 "$p/scripts/cooked_uris.py" "$repo/assets_dev/engine/models/rob_troglodyte.glb" > "$o/new_uris.txt"
echo "new cooked URIs: $(wc -l < "$o/new_uris.txt")"
bash "$s/validate_after_build.sh" "$o/validate.log"
echo "validation: $(grep -h '^Actor models' "$o/validate.log" | tail -1)"; tail -2 "$o/validate.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" troglodyte > "$o/viewer.log" 2>&1
echo "viewer rebuild exit $?"; tail -1 "$o/viewer.log"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_troglodyte_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_troglodyte.glb > "$o/cook_android.log" 2>&1
echo "android cook exit $?"; tail -1 "$o/cook_android.log"
python3 "$p/scripts/stale_textures.py" "$o/old_uris.txt" "$repo/assets_dev/engine/models/rob_troglodyte.glb" \
    > "$o/stale_troglodyte_textures.txt"
echo "stale texture files: $(wc -l < "$o/stale_troglodyte_textures.txt") -> $o/stale_troglodyte_textures.txt"
while read -r f; do
    case "$f" in
        "$repo"/assets_dev/engine/models/textures/*.oytex|"$repo"/assets_cooked/android/engine/models/textures/*.oytex)
            rm -f "$f" ;;
        *) echo "SKIP unexpected path $f" ;;
    esac
done < "$o/stale_troglodyte_textures.txt"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -5 "$o/cook_verify.log"
sha256sum "$p/export/rob_troglodyte.glb" "$repo/assets_source/engine/models/rob_troglodyte.glb" \
    "$repo/assets_source/engine/models/rob_troglodyte.cook.yml" "$repo/assets_dev/engine/models/rob_troglodyte.glb" \
    "$repo/assets_source/engine/models/rob_troglodyte_spear.glb"
