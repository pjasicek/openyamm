#!/usr/bin/env bash
# Before/after textured strips (views.py: front, 3/4, side, back, top 3/4) stacked: compare.sh <tag> <part>...
# -> work/views/<part>_<tag>.png (top: source, bottom: candidate). LOD level via LEVEL=n (0 default).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
tag=$1; shift
level=${LEVEL:-0}
cd "$here"; mkdir -p work/views work/lodglb
for part in "$@"; do
    for side in before cand; do
        if [[ $side == before ]]; then src=work/before/$part.glb; else src=work/cand/$tag/$part.glb; fi
        out=work/lodglb/${part}_${side}_${tag}_l$level.glb
        python3 scripts/lod_glb.py "$src" "$level" "$out"
        "$repo/tools/heavy.sh" 16 /snap/bin/blender -b --factory-startup --python scripts/views.py -- "$out" \
            "work/views/${part}_${side}_${tag}_l$level.png" tex 400 > /dev/null 2>&1
    done
    python3 scripts/stack.py "work/views/${part}_${tag}_l$level.png" \
        "work/views/${part}_before_${tag}_l$level.png" "source LOD$level" \
        "work/views/${part}_cand_${tag}_l$level.png" "candidate $tag LOD$level"
done
