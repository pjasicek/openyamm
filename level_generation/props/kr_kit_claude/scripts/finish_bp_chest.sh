#!/usr/bin/env bash
# Route BP chest (Kore's canister) after its 4K paint: AO bake -> maps -> split into body and lid (chest_split.py) ->
# finalize both -> the lid's open/close clips about its rear seam edge (chest_hinge.py) -> winding -> measures ->
# review strips (closed, and open). Usage: scripts/finish_bp_chest.sh <prop> [--from maps|split]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
slot="$here/scripts/vp_slot.sh"
blender=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
name=$1; from=${3:-bake}
[[ ${2:-} == --from ]] || from=bake
work="$here/work/$name"
cd "$here"
if [[ $from == bake ]]; then
    "$slot" 16 "${blender[@]}" --python scripts/blend_stage.py -- "$name" bake > "$work/bake.log" 2>&1
    grep -E "BAKED|Error|Traceback" "$work/bake.log" || true
fi
if [[ $from == bake || $from == maps ]]; then
    python3 scripts/maps.py "$name" | grep -E "EMISSIVE|METAL|MAPS_DONE"
    python3 scripts/glow_parts.py "$name" | grep -E "GLOW_PARTS" || true
fi
"$slot" 16 "${blender[@]}" --python scripts/chest_split.py -- "$name" > "$work/split.log" 2>&1
grep -E "SPLIT|HINGE|^LOD|EXPORTED|Error|Traceback" "$work/split.log" || true
python3 scripts/finalize.py "$name"
python3 scripts/finalize.py "$name" "${name}_lid"
python3 - "$name" <<'PY'
import json, sys
sys.path.insert(0, 'scripts')
from chest_hinge import add_hinge
name = sys.argv[1]
hinge = json.load(open(f'work/{name}/hinge.json'))
add_hinge(f'export/{name}_lid.glb', hinge['pivot_gltf'], json.load(open('props.json'))[name].get('chest', {}).get('open_deg', -100.0), 0.9)
print('HINGED', name, hinge['pivot_gltf'])
PY
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "export/$name.glb" "export/${name}_lid.glb" | tail -2
python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" "export/$name.glb" --json "$work/quality.json" | tail -3
python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" "export/${name}_lid.glb" --json "$work/quality_lid.json" | tail -3
"$slot" 16 "${blender[@]}" --python scripts/views.py -- "export/$name.glb,export/${name}_lid.glb" "review/${name}_tex.png" tex 420 > "$work/views.log" 2>&1
VIEWS_POSE=open "$slot" 16 "${blender[@]}" --python scripts/views.py -- "export/$name.glb,export/${name}_lid.glb" "review/${name}_open.png" tex 420 >> "$work/views.log" 2>&1
grep VIEWS "$work/views.log" || true
