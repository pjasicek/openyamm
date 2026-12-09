#!/bin/bash
# Install the Cradle's rows (export/kr_cradle_*.glb, export/kr_typebed_*.glb): winding check, then
# tools/install_model.py --world kore into output/kore/root (KORE_ROOT=assets_dev after lane E's mount switch).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$(cd "$(dirname "$0")/.." && pwd)"
root="${KORE_ROOT:-output/kore/root}"
cd "$repo"
for f in "$here"/export/kr_cradle_*.glb "$here"/export/kr_typebed_*.glb; do
  [[ $f == */kr_cradle_bed.glb ]] && continue          # a component of every row, not a model of its own
  out=$(python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$f" | tail -1)
  case "$out" in *": 0") ;; *) echo "winding check failed: $out" >&2; exit 1 ;; esac
  python3 level_generation/props/kr_structures_claude/tools/lod_check.py "$f" > /dev/null || { echo "bad LOD references: $f" >&2; exit 1; }
  args=(--world kore --cooker "$repo/output/kore/bin/openyamm_model_texture_cook")   # plan rule 6
  [[ "$root" != assets_dev ]] && args+=(--root "$root")
  python3 tools/install_model.py "$f" "${args[@]}" | tail -1
done
