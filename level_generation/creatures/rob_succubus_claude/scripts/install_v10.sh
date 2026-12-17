#!/usr/bin/env bash
# Install the Succubus v10 staff fist and staff clearance (orchestrator 2026-12-12: "succubus v10 is accepted ...
# Install word given", at ORDINARY heavy-slot priority), as the Witch v9 (rob_witch_claude/scripts/install_v9.sh): the
# cooked texture URIs of the current assets_dev copy recorded first, export/rob_succubus.glb through
# tools/install_model.py --engine (cook sidecar kept; the staff is unchanged and not reinstalled), winding on the source
# and runtime copies, cmp against assets_source, the actor-model validation (validate_after_build.sh: reported, not a
# stop), the review viewer rebuilt from the engine copy, check_viewer and check_composite, the Android cook of this model
# under the install lock, then only the replaced version's own stale cooked textures removed (in the old URI list, not in
# the new copy, not referenced by any other GLB under assets_dev, and listed unreferenced by cook_models.py --verify;
# rob_witch_claude/scripts/install_uris.py), and cook_models.py --verify. Logs in work/install_v10/.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_succubus_claude
o=$p/work/install_v10
n=rob_succubus
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
lock=$repo/assets_source/.cook-cache/install.lock
mkdir -p "$o"
python3 "$c/rob_witch_claude/scripts/install_uris.py" uris "$repo/assets_dev/engine/models/$n.glb" > "$o/uris_old.txt"
echo "old URIs: $(wc -l < "$o/uris_old.txt")"
cp -n "$repo/assets_source/engine/models/$n.glb" "$o/${n}_v7_installed.glb"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/$n.glb" --engine > "$o/install.log" 2>&1 \
  || { echo "install FAILED"; tail -5 "$o/install.log"; exit 1; }
echo "install exit 0"; tail -3 "$o/install.log"
cmp -s "$p/export/$n.glb" "$repo/assets_source/engine/models/$n.glb" && echo "SOURCE = export" || { echo "SOURCE DIFFERS"; exit 1; }
python3 "$wind" "$repo/assets_source/engine/models/$n.glb" | tail -1
python3 "$wind" "$repo/assets_dev/engine/models/$n.glb" | tail -1
python3 "$c/rob_witch_claude/scripts/install_uris.py" uris "$repo/assets_dev/engine/models/$n.glb" > "$o/uris_new.txt"
echo "new URIs: $(wc -l < "$o/uris_new.txt")"
"$s/heavyslot.sh" 6 bash "$s/validate_after_build.sh" "$o/validate.log"
echo "validation: $(grep -h '^Actor models' "$o/validate.log" | tail -1)"; tail -2 "$o/validate.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" succubus > "$o/viewer.log" 2>&1
echo "viewer rebuild exit $?"; tail -1 "$o/viewer.log"
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_succubus_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only "engine/models/$n.glb" > "$o/cook_android.log" 2>&1
echo "android cook exit $?"; tail -3 "$o/cook_android.log"
python3 "$c/rob_witch_claude/scripts/install_uris.py" stale "$o/uris_old.txt" "$repo/assets_dev/engine/models/$n.glb" \
    > "$o/stale_candidates.txt"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_before_clean.log" 2>&1
: > "$o/stale_succubus_textures.txt"
while read -r f; do
  case "$f" in
    "$repo"/assets_dev/engine/models/textures/*.oytex|"$repo"/assets_cooked/android/engine/models/textures/*.oytex)
      if grep -qx "unreferenced $f" "$o/cook_verify_before_clean.log"; then
        rm -f "$f" && echo "$f" >> "$o/stale_succubus_textures.txt"
      fi ;;
  esac
done < "$o/stale_candidates.txt"
echo "removed $(wc -l < "$o/stale_succubus_textures.txt") stale cooked textures of the replaced $n" \
     "(of $(wc -l < "$o/stale_candidates.txt") candidates)"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && w=0 || w=$?
echo "verify exit $w"; tail -5 "$o/cook_verify.log"
echo "verify lines naming this model's textures: $(grep -c -F -f "$o/uris_new.txt" "$o/cook_verify.log")"
sha256sum "$p/export/$n.glb" "$repo/assets_source/engine/models/$n.glb" "$repo/assets_dev/engine/models/$n.glb" \
    "$repo/assets_source/engine/models/${n}_staff.glb"
[[ -f "$repo/assets_source/engine/models/$n.cook.yml" ]] && sha256sum "$repo/assets_source/engine/models/$n.cook.yml"
echo INSTALL_V10_END
