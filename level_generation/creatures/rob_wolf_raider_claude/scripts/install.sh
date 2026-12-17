#!/usr/bin/env bash
# Install rob_wolf_raider (orchestrator 2026-12-11: "Then install rob_wolf_raider: --engine, cook sidecar, binding block,
# composite row and check_composite, validation 0 refused"; after rob_bear_claude/scripts/install.sh): winding on the
# exports, install_model.py --engine (body and the scimitar prop), the normal-map cook sidecars beside the sources
# (rise_of_baa/scripts/rob_normal_sidecars.py keys and header; desktop cook under the install lock), winding on the
# installed sources and runtime copies, the all-worlds actor-model validation. Log: work/install.txt.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_wolf_raider_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
models=$repo/assets_source/engine/models
lock=$repo/assets_source/.cook-cache/install.lock
L=$here/work/install.txt; : > "$L"
names=(rob_wolf_raider rob_wolf_raider_scimitar)
echo "== winding export" >> "$L"
for n in "${names[@]}"; do
  python3 "$wind" "$here/export/$n.glb" >> "$L" 2>&1
  sha256sum "$here/export/$n.glb" >> "$L"
done
echo "== install" >> "$L"
for n in "${names[@]}"; do
  "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$here/export/$n.glb" --engine >> "$L" 2>&1
  echo "install $n exit $?" >> "$L"
done
echo "== sidecars" >> "$L"
mkdir -p "$here/work/sidecar/cook_logs"
for n in "${names[@]}"; do
  if [ -f "$here/export/$n.cook.yml" ]; then
    cp "$here/export/$n.cook.yml" "$models/$n.cook.yml.tmp"
    mv "$models/$n.cook.yml.tmp" "$models/$n.cook.yml"
    cat "$models/$n.cook.yml" >> "$L"
    if flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile desktop --only "engine/models/$n.glb" \
         > "$here/work/sidecar/cook_logs/$n.log" 2>&1; then
      echo "COOKED $n" >> "$L"
    else
      echo "COOK FAILED $n (log work/sidecar/cook_logs/$n.log)" >> "$L"
    fi
    tail -2 "$here/work/sidecar/cook_logs/$n.log" >> "$L"
  fi
done
echo "== winding installed" >> "$L"
for n in "${names[@]}"; do
  python3 "$wind" "$models/$n.glb" >> "$L" 2>&1
  python3 "$wind" "$repo/assets_dev/engine/models/$n.glb" >> "$L" 2>&1
  sha256sum "$models/$n.glb" "$repo/assets_dev/engine/models/$n.glb" >> "$L"
done
echo "== validate" >> "$L"
"$s/heavyslot.sh" 6 bash "$s/validate_after_build.sh" "$here/work/validate_actor_models.log" >> "$L" 2>&1
tail -3 "$here/work/validate_actor_models.log" >> "$L"
echo END >> "$L"
