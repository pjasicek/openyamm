#!/usr/bin/env bash
# Install one engine creature GLB after an audit fix (lane F3, 2026-12-12; the procedure the orchestrator set with the
# executioner): the installed copy is kept first as <old glb> (it must equal assets_source's current file), then
# install_model.py --engine (an existing cook sidecar is kept), winding on both installed copies, the engine's
# actor-model validation, the review viewer rebuilt from the engine copy, check_viewer and check_composite, the
# Android cook of this model under the install lock, and only the replaced model's own stale cooked textures
# removed (Android and desktop: install_model's desktop cook left the devil's 11 old ones in assets_dev): the cook keys of <old glb> that the new source no longer has (cook_keys.py), each one only if
# cook_models.py --verify lists it unreferenced. --verify then runs again; problems of other models are reported,
# not touched. Validation and verify failures are logged, not fatal; a failed install stops the script.
# Usage: f3_install.sh <project dir> <model name, e.g. rob_devil> <viewer family id> <old glb>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$1; n=$2; fam=$3; old=$4
o=$p/work/install
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
lock=$repo/assets_source/.cook-cache/install.lock
T=$repo/assets_cooked/android/engine/models/textures
TD=$repo/assets_dev/engine/models/textures
export HEAVYSLOT_PRIO=1
mkdir -p "$o"
cmp -s "$old" "$repo/assets_source/engine/models/$n.glb" || { echo "old glb is not the installed one"; exit 1; }
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/$n.glb" --engine \
    > "$o/install_f3.log" 2>&1 || { echo "install FAILED"; tail -5 "$o/install_f3.log"; exit 1; }
tail -2 "$o/install_f3.log"
python3 "$wind" "$repo/assets_source/engine/models/$n.glb"
python3 "$wind" "$repo/assets_dev/engine/models/$n.glb"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate_f3.log"
tail -1 "$o/validate_f3.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" "$fam"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/$(basename "$p")/review/viewer/index.html" 180 \
    > "$o/check_viewer_f3.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer_f3.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/review/gates/check_composite_f3.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only "engine/models/$n.glb" > "$o/cook_android_f3.log" 2>&1
tail -1 "$o/cook_android_f3.log"
python3 "$s/cook_keys.py" "$old" | sort -u > "$o/keys_old.txt"
python3 "$s/cook_keys.py" "$repo/assets_source/engine/models/$n.glb" | sort -u > "$o/keys_new.txt"
comm -23 "$o/keys_old.txt" "$o/keys_new.txt" > "$o/keys_gone.txt"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_f3.log" 2>&1
: > "$o/removed_android.txt"
while read -r k; do
  for f in "$T/$k.oytex" "$TD/$k.oytex"; do
    if grep -qx "unreferenced $f" "$o/cook_verify_f3.log"; then rm -f "$f" && echo "$f" >> "$o/removed_android.txt"; fi
  done
done < "$o/keys_gone.txt"
echo "removed $(wc -l < "$o/removed_android.txt") stale cooked textures (Android, desktop) of the replaced $n (of $(wc -l < "$o/keys_gone.txt") gone keys)"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_f3b.log" 2>&1 && w=0 || w=$?
echo "verify exit $w: $(tail -1 "$o/cook_verify_f3b.log"); of this model: $(cat "$o/keys_new.txt" "$o/keys_gone.txt" | grep -c -f - "$o/cook_verify_f3b.log")"
sha256sum "$p/export/$n.glb" "$repo/assets_source/engine/models/$n.glb" "$repo/assets_dev/engine/models/$n.glb"
[[ -f "$repo/assets_source/engine/models/$n.cook.yml" ]] && sha256sum "$repo/assets_source/engine/models/$n.cook.yml"
echo F3_INSTALL_END
