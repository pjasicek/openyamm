#!/usr/bin/env bash
# The bear's normal-map cook sidecar beside its source, then a desktop cook under the install lock: the copy-and-cook
# steps of rise_of_baa/scripts/rob_normal_sidecars_install.sh (its generator stops on rob_ancient_vampire's existing
# normal keys, so the stage step is this project's export/rob_bear.cook.yml, written with the same keys and header).
# Then the all-worlds actor-model validation again.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_bear_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
models=$repo/assets_source/engine/models
lock=$repo/assets_source/.cook-cache/install.lock
L=$here/work/install_sidecar.txt; : > "$L"
cp "$here/export/rob_bear.cook.yml" "$models/rob_bear.cook.yml.tmp"
mv "$models/rob_bear.cook.yml.tmp" "$models/rob_bear.cook.yml"
cat "$models/rob_bear.cook.yml" >> "$L"
mkdir -p "$here/work/sidecar/cook_logs"
if flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile desktop --only engine/models/rob_bear.glb \
     > "$here/work/sidecar/cook_logs/rob_bear.log" 2>&1; then
  echo "COOKED rob_bear" >> "$L"
else
  echo "COOK FAILED (log work/sidecar/cook_logs/rob_bear.log)" >> "$L"
fi
tail -2 "$here/work/sidecar/cook_logs/rob_bear.log" >> "$L"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
  "$repo/assets_dev/engine/models/rob_bear.glb" >> "$L" 2>&1
sha256sum "$models/rob_bear.glb" "$repo/assets_dev/engine/models/rob_bear.glb" >> "$L"
"$s/heavyslot.sh" 6 bash "$s/validate_after_build.sh" "$here/work/validate_actor_models_2.log" >> "$L" 2>&1
tail -3 "$here/work/validate_actor_models_2.log" >> "$L"
echo END >> "$L"
