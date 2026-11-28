#!/usr/bin/env bash
# One candidate of one part: reduce -> normals -> Blender LODs (heavy.sh 16) -> pack into work/cand/<tag>/<part>.glb.
# Usage: scripts/build.sh <part> <tag> [reduce.py options and group=ratio ...]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
py="$here/../lod_repair_claude/venv/bin/python"
part=$1; tag=$2; shift 2
cd "$here"
"$py" scripts/reduce.py "$part" "$tag" "$@" 2>/dev/null | tee "work/${part}_${tag}.log"
"$py" scripts/prep_build.py "$part" "$tag" 2>/dev/null
"$repo/tools/heavy.sh" 16 /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/blend_lods.py -- \
    "work/${part}_${tag}_b.npz" "work/${part}_${tag}_lods.npz" > "work/${part}_${tag}_blender.log" 2>&1
grep -E "^LODS|Error|Traceback" "work/${part}_${tag}_blender.log" || true
mkdir -p "work/cand/$tag"
python3 scripts/pack.py "$part" "work/${part}_${tag}_lods.npz" "work/cand/$tag/$part.glb" | tail -1
