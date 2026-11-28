#!/usr/bin/env bash
# Rebuild and install the body and hatch from their archived Meshy geometry, 4K paints and fitted PartUV layouts.
set -euo pipefail
kit="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$kit/../../.." && pwd)"
slot="$repo/level_generation/projects/hesper_hive/tools/slot.sh"
blender=/snap/bin/blender
parts=(hh_breach_cache hh_breach_cache_lid)
cd "$repo"
python3 "$kit/scripts/build_breach_cache.py"
for part in "${parts[@]}"; do
    "$slot" 16 "$blender" -b --factory-startup -t 12 --python-exit-code 1 --python "$kit/scripts/breach_cache_atlas.py" -- "$part"
    "$slot" 12 "$blender" -b --factory-startup -t 12 --python-exit-code 1 --python "$kit/scripts/breach_cache_lods.py" -- "$part"
    "$slot" 8 python3 "$kit/scripts/breach_cache_paint.py" "$part"
    python3 level_generation/creatures/claude_shared/texture_quality.py "$kit/export/$part.glb" \
        --json "$kit/work/hh_breach_cache/$part/quality.json"
done
python3 "$kit/scripts/breach_cache_receipt.py"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py \
    "$kit/export/hh_breach_cache.glb" "$kit/export/hh_breach_cache_lid.glb"
for part in "${parts[@]}"; do
    "$slot" 6 python3 tools/install_model.py "$kit/export/$part.glb" --world hesper --root output/hesper_hive/root
done
