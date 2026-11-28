#!/usr/bin/env bash
# One prop from its Smart Topology return to the finished export:
#   prep_uv (Blender, slot) -> layout gate (texture_quality on the upload: atlas >= 65 %, stretch p90 <= 1.5,
#   spread <= 1.3, fragments <= 3% of the surface) -> 4K paint -> finish.
# Stops at the gate without spending. Usage: scripts/run_prop.sh <prop>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
slot="$repo/level_generation/projects/hesper_hive/tools/slot.sh"
name=$1
work="$here/work/$name"; mkdir -p "$work"
exec 9>"$work/run.lock"
flock 9
cd "$here"
version=$(python3 -c 'import json,sys; print(json.load(open("props.json"))[sys.argv[1]].get("layout_version", "v1"))' "$name")
if [[ -s export/$name.glb && -s review/${name}_tex.png && -s "$work/quality.json" && -s "meshy/$name/upload_$version.glb" && export/$name.glb -nt "meshy/$name/upload_$version.glb" ]]; then
    python3 scripts/check_layout.py "$name"
    echo "RUN_PROP_DONE $name (already exported and reviewed)"
    exit 0
fi
if [[ ! -f meshy/$name/upload_$version.glb ]]; then
    "$slot" "${PROP_CAP:-16}" /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/prep_uv.py -- "$name" "$version" \
        > "$work/prep.log" 2>&1
    grep -E "DROPPED|RETURN|LOD0 tris|UV_REPORT|FALLBACK|PREP_DONE|Error|Traceback" "$work/prep.log"
fi
python3 "$repo/level_generation/creatures/claude_shared/texture_quality.py" "$work/upload_mat.glb" \
    --json "$work/upload_quality.json" --heatmap "$work/upload_heat" > "$work/upload_quality.txt" 2>&1
python3 scripts/check_layout.py "$name"
python3 scripts/kit.py retex-request "$name" "$version" > /dev/null
scripts/meshy_job.sh "${name}_retex_$version" retexture 10 "retexture meshy-7 4K PBR on our UVs" > "$work/retex.log" 2>&1 \
    || { tail -3 "$work/retex.log"; exit 4; }
scripts/finish.sh "$name"
echo "RUN_PROP_DONE $name"
