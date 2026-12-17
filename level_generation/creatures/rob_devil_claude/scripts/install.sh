#!/usr/bin/env bash
# Install rob_devil (coordinator: user approved the route (r4); r5 = open items + 1K head set, 2026-12-10; r6 = the whip in a closed fist after user feedback, 2026-12-11): winding on the export, install_model.py
# --engine, winding on the installed source and runtime copy, the all-worlds actor-model validation.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_devil_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
L=$here/work/install.txt; : > "$L"
echo "== winding export" >> "$L"
python3 "$wind" "$here/export/rob_devil.glb" >> "$L" 2>&1
sha256sum "$here/export/rob_devil.glb" >> "$L"
echo "== install" >> "$L"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$here/export/rob_devil.glb" --engine >> "$L" 2>&1
echo "install exit $?" >> "$L"
echo "== winding installed" >> "$L"
python3 "$wind" "$repo/assets_source/engine/models/rob_devil.glb" >> "$L" 2>&1
python3 "$wind" "$repo/assets_dev/engine/models/rob_devil.glb" >> "$L" 2>&1
sha256sum "$repo/assets_source/engine/models/rob_devil.glb" "$repo/assets_dev/engine/models/rob_devil.glb" >> "$L"
echo "== validate" >> "$L"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$here/work/validate_actor_models.log" >> "$L" 2>&1
tail -3 "$here/work/validate_actor_models.log" >> "$L"
echo END >> "$L"
