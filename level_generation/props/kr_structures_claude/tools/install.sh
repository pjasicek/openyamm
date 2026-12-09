#!/bin/bash
# Install lane P's accepted decoration GLBs (set pieces in export/, wave-0 boxes in boxes/) into Kore's package:
#   tools/install.sh [name ...]          (default: every export/*.glb; a box only when named, so a rerun never puts
#                                         a box back over a finished model of another project)
# Winding check first (0 inverted closed parts), then tools/install_model.py --world kore. Until lane E's mount
# switch lands (plan rule 9) the runtime copy goes to the private root output/kore/root (KORE_ROOT overrides; set
# KORE_ROOT=assets_dev after the switch).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$(cd "$(dirname "$0")/.." && pwd)"
root="${KORE_ROOT:-output/kore/root}"
cd "$repo"
files=()
if [[ $# -eq 0 ]]; then
  files=("$here"/export/*.glb)
else
  for n in "$@"; do
    if [[ -f "$n" ]]; then files+=("$n");                       # a path: another lane's export (lane C's hives)
  elif [[ -f "$here/export/$n.glb" ]]; then files+=("$here/export/$n.glb"); else files+=("$here/boxes/$n.glb"); fi
  done
fi
for f in "${files[@]}"; do
  out=$(python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$f" | tail -1)
  case "$out" in *": 0") ;; *) echo "winding check failed: $out" >&2; exit 1 ;; esac
  # one bad LOD reference makes the game refuse the world's whole decoration set (stint 3)
  python3 "$here/tools/lod_check.py" "$f" > /dev/null || { python3 "$here/tools/lod_check.py" "$f" >&2; exit 1; }
  args=(--world kore --cooker "$repo/output/kore/bin/openyamm_model_texture_cook")   # plan rule 6: lane E's cooker
  [[ "$root" != assets_dev ]] && args+=(--root "$root")
  python3 tools/install_model.py "$f" "${args[@]}" | tail -2
done
