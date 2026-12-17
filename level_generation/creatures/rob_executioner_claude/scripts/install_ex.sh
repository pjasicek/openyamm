#!/usr/bin/env bash
# Install rob_executioner (orchestrator 2's "install rob_executioner", 2026-12-11): normal-map cook sidecars beside the
# sources first (rob_normal_sidecars.py's keys, only for GLBs with normal maps), winding on the exports, both GLBs with
# install_model.py --engine, winding and hashes of the installed copies, the all-worlds validation after any build.
# Log: work/install.txt
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/rob_executioner_claude
s=$repo/level_generation/creatures/rise_of_baa/scripts
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
M=$repo/assets_source/engine/models
L=$here/work/install.txt; : > "$L"
for n in rob_executioner rob_executioner_scythe; do
  echo "== $n" >> "$L"
  python3 "$wind" "$here/export/$n.glb" >> "$L" 2>&1
  sha256sum "$here/export/$n.glb" >> "$L"
  if "$G" "$here/scripts/has_normals_ex.py" "$here/export/$n.glb" >> "$L" 2>&1; then
    printf '%s' "# Rise of Baa, engine-installed: the normal maps cook as the worlds/*/models creatures' do (full size on
# desktop, weak relief lifted; tools/cook/model_textures.yml), rob_POLISH 2026-12-11.
normal_scale: {desktop: 1, android: 0.5}
normal_relief: {target: 0.25, max: 3}
" > "$M/$n.cook.yml.tmp"
    mv "$M/$n.cook.yml.tmp" "$M/$n.cook.yml"
    echo "sidecar $M/$n.cook.yml" >> "$L"
  fi
  "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$here/export/$n.glb" --engine >> "$L" 2>&1
  echo "install $n exit $?" >> "$L"
  python3 "$wind" "$M/$n.glb" >> "$L" 2>&1
  python3 "$wind" "$repo/assets_dev/engine/models/$n.glb" >> "$L" 2>&1
  sha256sum "$M/$n.glb" "$repo/assets_dev/engine/models/$n.glb" >> "$L"
done
echo "== validate" >> "$L"
bash "$s/validate_after_build.sh" "$here/work/validate_after_build.log" >> "$L" 2>&1
echo "validate exit $?" >> "$L"
tail -5 "$here/work/validate_after_build.log" >> "$L"
echo END >> "$L"
