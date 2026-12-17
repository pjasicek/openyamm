#!/usr/bin/env bash
# Install reviewed replacements. One whitespace-separated f3_install.sh argument list per line:
# /absolute/project rob_model viewer_family /absolute/old.glb
# Run with bash install_batch.sh /absolute/models.txt. Existing cook sidecars stay in place.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
c=$(realpath "$s/../..")
repo=$(realpath "$c/../..")
source_dir=$repo/assets_source/engine/models
desktop=$repo/assets_dev/engine/models
android=$repo/assets_cooked/android/engine/models
lock=$repo/assets_source/.cook-cache/install.lock
gate=$s/../locks/install_batch.lock
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
models=${1:?expected a batch file}
mapfile -t rows < "$models"
declare -A seen=() families=()

# Fail before the first install if any backup is stale or a row points outside the approved projects.
for row in "${rows[@]}"; do
    read -r p n fam old extra <<< "$row"
    [[ $p == "$c"/rob_* && $(realpath "$p") == "$p" && $n =~ ^rob_[a-z0-9_]+$ &&
       $fam =~ ^[a-z0-9_]+$ && $old == /* && -z $extra && -z ${seen[$n]+x} ]] ||
        { echo "Invalid or duplicate batch row: $row" >&2; exit 1; }
    jq -e --arg id "$fam" --arg dir "${p#"$c/"}" \
        'any(.families[]; .id == $id and .dir == $dir and .installed)' "$s/../viewer/families.json" >/dev/null
    [[ -s $p/export/$n.glb && ! $old -ef $source_dir/$n.glb ]]
    cmp "$old" "$source_dir/$n.glb"
    if [[ -f $p/export/$n.cook.yml ]]; then
        cmp "$p/export/$n.cook.yml" "$source_dir/$n.cook.yml"
    fi
    seen[$n]=1
    families[$fam]=$p
done
(( ${#rows[@]} > 0 )) || { echo "Empty batch" >&2; exit 1; }

if [[ $# == 1 ]]; then
    read -r first _ <<< "${rows[0]}"
    logs=$(mktemp -d "$first/work/install_batch.XXXXXXXX")
    echo "Batch logs: $logs"
    cp "$models" "$logs/models.txt"
    # Queue before taking a heavy slot. The actual cooker lock is taken by install_model.py itself.
    mkdir -p "$(dirname "$gate")"
    exec 8>"$gate"
    flock -x 8
    flock -x "$lock" true
    exec "$s/heavyslot.sh" 10 bash "$s/install_batch.sh" "$logs/models.txt" run
fi

logs=$(dirname "$models")
[[ $2 == run && $models == "$c"/rob_*/work/install_batch.*/models.txt ]]
trap 'echo "Batch failed at line $LINENO. See $logs" >&2' ERR
for row in "${rows[@]}"; do
    read -r p n fam old <<< "$row"
    python3 "$wind" "$p/export/$n.glb"
done
for row in "${rows[@]}"; do
    read -r p n fam old <<< "$row"
    echo "Installing $n"
    cmp "$old" "$source_dir/$n.glb"
    python3 "$repo/tools/install_model.py" "$p/export/$n.glb" --engine > "$logs/$n.desktop" 2>&1
    cmp "$p/export/$n.glb" "$source_dir/$n.glb"
    python3 "$wind" "$source_dir/$n.glb" "$desktop/$n.glb"
    sha256sum "$source_dir/$n.glb" "$desktop/$n.glb" | tee -a "$logs/sha256.txt"
    python3 "$s/cook_keys.py" "$old" >> "$logs/old"
    python3 "$s/cook_keys.py" "$source_dir/$n.glb" >> "$logs/new"
done

# Give the cooker all selected textures in one run so its workers can share the expensive ones.
flock -x "$lock" python3 "$s/cook_android_batch.py" "${!seen[@]}" > "$logs/batch.android" 2>&1
sha256sum --check --quiet "$logs/sha256.txt"

# Only prune keys the batch replaced and the global verifier reports unreferenced under the install lock.
sort -u -o "$logs/new" "$logs/new"
comm -23 <(sort -u "$logs/old") "$logs/new" > "$logs/gone"
verify_cooks() {
    python3 "$repo/tools/cook_models.py" --verify > "$1" 2>&1 || grep -q '^Verified .* problems$' "$1"
    tail -1 "$1"
}
(
    flock -x 9
    verify_cooks "$logs/verify.log"
    while read -r key; do
        [[ $key =~ ^[a-f0-9]{32}$ ]]
        for root in "$desktop" "$android"; do
            file=$root/textures/$key.oytex
            if grep -Fqx "unreferenced $file" "$logs/verify.log"; then
                rm "$file"
                echo "$file" >> "$logs/removed"
            fi
        done
    done < "$logs/gone"
    if [[ -s $logs/removed ]]; then
        echo "Removed $(wc -l < "$logs/removed") stale batch textures"
        verify_cooks "$logs/verify-final.log"
    else
        cp "$logs/verify.log" "$logs/verify-final.log"
    fi
    if grep -Ff "$logs/new" -f "$logs/gone" "$logs/verify-final.log"; then exit 1; fi
) 9>"$lock"

# The inherited batch lock can go as soon as the last cook and verification are complete.
if [[ /proc/self/fd/8 -ef $gate ]]; then
    flock -u 8
    exec 8>&-
fi
bash "$s/validate_actor_models.sh" "$logs/actors.log" | grep -Fx 'exit 0'
grep -F ', 0 refused' "$logs/actors.log"
for fam in "${!families[@]}"; do
    p=${families[$fam]}
    if [[ $fam == winged_priest ]]; then
        # A carries four crescents. B and C resolve separate variants on both the body and its attachment.
        bash "$p/scripts/viewer_bc.sh" installed --build-only > "$logs/$fam.viewer-build" 2>&1
    elif [[ $fam == spider ]]; then
        # The widow has its own GLB and the original Wolf Spider shares the same viewer.
        OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 bash "$p/scripts/f4_viewer.sh" installed > "$logs/$fam.viewer-build" 2>&1
    elif [[ $fam == soldier ]]; then
        # The Soldier viewer also resolves the attachment material variant for each tier.
        OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 "$p/scripts/viewer_rob.py" "$source_dir/rob_soldier.glb" \
            "a=$source_dir/rob_soldier_spear.glb" "b=$source_dir/rob_soldier_glaive.glb" \
            "c=$source_dir/rob_soldier_glaive.glb" > "$logs/$fam.viewer-build" 2>&1
    else
        python3 "$s/rob_review_viewer.py" "$fam" > "$logs/$fam.viewer-build" 2>&1
    fi
    if [[ $fam == crossbowman ]]; then
        python3 "$p/scripts/xb_viewer_extra.py" installed >> "$logs/$fam.viewer-build" 2>&1
    fi
    node "$c/claude_shared/check_viewer.mjs" \
        "http://127.0.0.1:8912/level_generation/creatures/${p#"$c/"}/review/viewer/index.html" 180 \
        > "$logs/$fam.viewer.json" 2>&1
    jq -e '.switched > 0 and (.failed | length) == 0' "$logs/$fam.viewer.json" >/dev/null
    echo "$fam viewer passed"
done
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$logs/composite.json" 2>&1
echo "Batch passed: $logs"
