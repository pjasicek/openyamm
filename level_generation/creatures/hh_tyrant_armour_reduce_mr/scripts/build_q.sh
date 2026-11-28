#!/usr/bin/env bash
# A qem.py candidate of one part -> Blender LODs (heavy.sh 16) -> work/cand/<tag>/<part>.glb.
# Usage: scripts/build_q.sh <part> <qem tag> <candidate tag>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
part=$1; q=$2; tag=$3
cd "$here"
python3 scripts/prep_q.py "$part" "$q"
"$repo/tools/heavy.sh" 16 /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/blend_lods.py -- \
    "work/${part}_${q}_b.npz" "work/${part}_${q}_lods.npz" > "work/${part}_${q}_blender.log" 2>&1
grep -E "^LODS|Error|Traceback" "work/${part}_${q}_blender.log" || true
mkdir -p "work/cand/$tag"
python3 scripts/pack.py "$part" "work/${part}_${q}_lods.npz" "work/cand/$tag/$part.glb" | tail -1
