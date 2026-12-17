#!/usr/bin/env bash
# Install rob_archdevil (coordinator 2026-12-11: a2c read right against xm1430, install now): winding on the export, install_model.py
# --engine, winding on the installed source and runtime copy, the all-worlds actor-model validation (validate_after_build.sh: waits out a shared build).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_archdevil_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
L=$here/work/install.txt; : > "$L"
echo "== winding export" >> "$L"
python3 "$wind" "$here/export/rob_archdevil.glb" >> "$L" 2>&1
sha256sum "$here/export/rob_archdevil.glb" >> "$L"
echo "== install" >> "$L"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$here/export/rob_archdevil.glb" --engine >> "$L" 2>&1
echo "install exit $?" >> "$L"
echo "== winding installed" >> "$L"
python3 "$wind" "$repo/assets_source/engine/models/rob_archdevil.glb" >> "$L" 2>&1
python3 "$wind" "$repo/assets_dev/engine/models/rob_archdevil.glb" >> "$L" 2>&1
sha256sum "$repo/assets_source/engine/models/rob_archdevil.glb" "$repo/assets_dev/engine/models/rob_archdevil.glb" >> "$L"
echo "== validate" >> "$L"
bash "$s/validate_after_build.sh" "$here/work/validate_actor_models.log" >> "$L" 2>&1
tail -3 "$here/work/validate_actor_models.log" >> "$L"
echo END >> "$L"
