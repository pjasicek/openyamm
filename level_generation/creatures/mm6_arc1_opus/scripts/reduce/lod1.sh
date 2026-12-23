#!/usr/bin/env bash
# lod1.sh <targets,...>: texture-aware collapse of the installed LOD0 for LOD1 -> work/reduce/build/lod1/tris.npz (write_lod.py --set 1=... puts a target into a model)
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; B=$W/build/lod1; mkdir -p $B $W/tmp; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=4
$PY $S/weights1.py $W/before/source_mm6_arc1.glb $S/cfg/lod1.json $B/w.npz; $PY $S/qem.py $W/before/source_mm6_arc1.glb Archer $B/tris.npz $1 --weights $B/w.npz
