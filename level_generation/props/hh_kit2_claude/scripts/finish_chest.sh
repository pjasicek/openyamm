#!/usr/bin/env bash
# Build, lay out, paint, check and install a chest's body and lid from its finished shell and liner exports
# (export/<chest>_shell.glb, export/<chest>_liner.glb from run_prop.sh). Usage: scripts/finish_chest.sh <chest> [mouth]
set -euo pipefail
kit="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$kit/../../.." && pwd)"
slot="$repo/level_generation/projects/hesper_hive/tools/slot.sh"
blender=/snap/bin/blender
chest=$1
parts=("$chest" "${chest}_lid")
cd "$repo"
python3 "$kit/scripts/build_chest.py" "$chest" ${2:-}
for part in "${parts[@]}"; do
    "$slot" 16 "$blender" -b --factory-startup -t 12 --python-exit-code 1 --python "$kit/scripts/chest_atlas.py" -- "$part" ${REPACK:+--repack}
    "$slot" 12 "$blender" -b --factory-startup -t 12 --python-exit-code 1 --python "$kit/scripts/chest_lods.py" -- "$part"
    "$slot" 8 python3 "$kit/scripts/chest_paint.py" "$part"
    python3 level_generation/creatures/claude_shared/texture_quality.py "$kit/export/$part.glb" \
        --json "$kit/work/$chest/$part/quality.json" | tail -3
done
python3 "$kit/scripts/fix_winding.py" "$kit/export/$chest.glb" "$kit/export/${chest}_lid.glb"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$kit/export/$chest.glb" "$kit/export/${chest}_lid.glb"
