#!/usr/bin/env bash
# Install rob_bear (orchestrator: "install rob_bear", 2026-12-11): winding on the export, install_model.py --engine,
# the normal-map cook sidecar beside the source (rob_normal_sidecars_install.sh, cooks desktop), winding on the
# installed source and runtime copy, the all-worlds actor-model validation (after any running build).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_bear_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
L=$here/work/install.txt; : > "$L"
echo "== winding export" >> "$L"
python3 "$wind" "$here/export/rob_bear.glb" >> "$L" 2>&1
sha256sum "$here/export/rob_bear.glb" >> "$L"
echo "== install" >> "$L"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$here/export/rob_bear.glb" --engine >> "$L" 2>&1
echo "install exit $?" >> "$L"
echo "== sidecar" >> "$L"
mkdir -p "$here/work/sidecar/stage" "$here/work/sidecar/cook_logs"
bash "$s/rob_normal_sidecars_install.sh" "$here/work/sidecar/stage" rob_bear >> "$L" 2>&1
echo "sidecar exit $?" >> "$L"
cat "$repo/assets_source/engine/models/rob_bear.cook.yml" >> "$L" 2>&1
echo "== winding installed" >> "$L"
python3 "$wind" "$repo/assets_source/engine/models/rob_bear.glb" >> "$L" 2>&1
python3 "$wind" "$repo/assets_dev/engine/models/rob_bear.glb" >> "$L" 2>&1
sha256sum "$repo/assets_source/engine/models/rob_bear.glb" "$repo/assets_dev/engine/models/rob_bear.glb" >> "$L"
echo "== validate" >> "$L"
"$s/heavyslot.sh" 6 bash "$s/validate_after_build.sh" "$here/work/validate_actor_models.log" >> "$L" 2>&1
tail -3 "$here/work/validate_actor_models.log" >> "$L"
echo END >> "$L"
