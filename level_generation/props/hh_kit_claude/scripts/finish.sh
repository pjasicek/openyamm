#!/usr/bin/env bash
# After the retexture is downloaded: AO bake -> maps (grade, emission, normal, MR, gutter fill) -> LODs and export ->
# emission/pulse + LOD chain -> winding check -> texture measures -> review strip.
# Blender runs take a hive slot (cap 16, or PROP_CAP). Usage: scripts/finish.sh <prop> [--from maps|export]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
slot="$repo/level_generation/projects/hesper_hive/tools/slot.sh"
blender=(/snap/bin/blender -b --factory-startup --python-exit-code 1)
name=$1; from=${3:-bake}
[[ ${2:-} == --from ]] || from=bake
work="$here/work/$name"; mkdir -p "$work"
cd "$here"
if [[ $from == bake ]]; then
    "$slot" "${PROP_CAP:-16}" "${blender[@]}" --python scripts/blend_stage.py -- "$name" bake > "$work/bake.log" 2>&1
    grep -E "BAKED|Error|Traceback" "$work/bake.log" || true
fi
if [[ $from == bake || $from == maps ]]; then
    python3 scripts/maps.py "$name" | grep -E "EMISSIVE|METAL|MAPS_DONE"
fi
"$slot" "${PROP_CAP:-16}" "${blender[@]}" --python scripts/blend_stage.py -- "$name" export > "$work/export.log" 2>&1
grep -E "^LOD|EXPORTED|Error|Traceback" "$work/export.log" || true
python3 scripts/finalize.py "$name"
if [[ $name == hh_imp_vent ]]; then
    python3 scripts/collapse_vent.py --repair
fi
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "export/$name.glb" | tail -1
python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" "export/$name.glb" \
    --json "$work/quality.json" | tail -4
"$slot" "${PROP_CAP:-16}" "${blender[@]}" --python scripts/views.py -- "export/$name.glb" "review/${name}_tex.png" tex 420 \
    > "$work/views.log" 2>&1
grep VIEWS "$work/views.log" || true
