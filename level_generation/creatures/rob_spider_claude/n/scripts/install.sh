#!/usr/bin/env bash
# Install rob_spider (tier A) and rob_spider_widow (tiers B, C) (coordinator: r5 approved with C's hair darkened,
# 2026-12-11): winding on the exports, install_model.py --engine, winding on the installed source and runtime copies,
# the all-worlds actor-model validation. Log: n/work/install.txt
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
n=$repo/level_generation/creatures/rob_spider_claude/n
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
L=$n/work/install.txt; : > "$L"
for M in rob_spider rob_spider_widow; do
  echo "== $M winding export" >> "$L"
  python3 "$wind" "$n/export/$M.glb" >> "$L" 2>&1
  sha256sum "$n/export/$M.glb" >> "$L"
  echo "== $M install" >> "$L"
  "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$n/export/$M.glb" --engine >> "$L" 2>&1
  echo "install exit $?" >> "$L"
  echo "== $M winding installed" >> "$L"
  python3 "$wind" "$repo/assets_source/engine/models/$M.glb" >> "$L" 2>&1
  python3 "$wind" "$repo/assets_dev/engine/models/$M.glb" >> "$L" 2>&1
  sha256sum "$repo/assets_source/engine/models/$M.glb" "$repo/assets_dev/engine/models/$M.glb" >> "$L"
done
echo "== validate" >> "$L"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$n/work/validate_actor_models.log" >> "$L" 2>&1
tail -3 "$n/work/validate_actor_models.log" >> "$L"
echo END >> "$L"
