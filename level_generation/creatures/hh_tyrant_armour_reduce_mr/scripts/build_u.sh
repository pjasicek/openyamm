#!/usr/bin/env bash
# Final route of one part: LOD0 = qem.py <tag0>; LOD1-3 = the creature project's collapse (Blender decimate, UVs kept,
# heavy.sh 16) to 0.5 / 0.25 / 0.12 of LOD0, taken from the qem.py pre-cut <tag1> (started from LOD0, exact UVs: fewer
# Blender collapses, fewer UVs off the charts) for the levels in [levels] (default 123), else from LOD0
# -> work/cand/<cand>/<part>.glb.
# Usage: scripts/build_u.sh <part> <tag0> <tag1> <cand> [levels]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
part=$1; t0=$2; t1=$3; cand=$4; levels=${5:-123}
cd "$here"
python3 scripts/prep_q.py "$part" "$t0"
python3 scripts/prep_q.py "$part" "$t1"
"$repo/tools/heavy.sh" 16 /snap/bin/blender -b --factory-startup --python-exit-code 1 --python scripts/blend_lods.py -- \
    "work/${part}_${t0}_b.npz" "work/${part}_${t0}_lods.npz" "work/${part}_${t1}_b.npz" "$levels" > "work/${part}_${t0}_blender.log" 2>&1
grep -E "^LOD|Error|Traceback" "work/${part}_${t0}_blender.log" || true
mkdir -p "work/cand/$cand"
python3 scripts/pack.py "$part" "work/${part}_${t0}_lods.npz" "work/cand/$cand/$part.glb" | tail -1
