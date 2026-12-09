#!/usr/bin/env bash
# Install the kit's finished exports into Kore's package (private root output/kore/root until lane E's mount switch,
# plan rule 9; KORE_ROOT=assets_dev after it): winding check (0 inverted closed parts) first, then
# tools/install_model.py --world kore with lane E's cooker (plan rule 6). Log: work/install.log
# Usage: scripts/install.sh <export name> ...   (e.g. kr_canister kr_canister_lid)
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
kit=level_generation/props/kr_kit_claude
root="${KORE_ROOT:-output/kore/root}"
cd "$repo"
rc=0
for m in "$@"; do
  out=$(python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$kit/export/$m.glb" | tail -1)
  case "$out" in *": 0") ;; *) echo "INSTALL $m refused: $out" | tee -a "$kit/work/install.log"; rc=1; continue ;; esac
  # LOD references (19:05: a stale chain on a cut copy made the engine refuse Kore's whole decoration set).
  if ! python3 level_generation/props/kr_structures_claude/tools/lod_check.py "$kit/export/$m.glb" > /dev/null; then
    echo "INSTALL $m refused: bad LOD references (tools/lod_check.py)" | tee -a "$kit/work/install.log"; rc=1; continue
  fi
  args=(--world kore --cooker "$repo/output/kore/bin/openyamm_model_texture_cook")
  [[ "$root" != assets_dev ]] && args+=(--root "$root")
  python3 tools/install_model.py "$kit/export/$m.glb" "${args[@]}" > "$kit/work/install_$m.log" 2>&1
  r=$?
  echo "INSTALL $m rc=$r $(tail -1 "$kit/work/install_$m.log")" | tee -a "$kit/work/install.log"
  (( r == 0 )) || rc=1
done
exit $rc
