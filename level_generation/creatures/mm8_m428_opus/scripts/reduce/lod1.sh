#!/usr/bin/env bash
# lod1.sh <cfg> <targets,...> <base candidate.glb> <out prefix>: LOD1 of each target -> cand/<prefix><target>.glb (texture-aware collapse of LOD0, scripts/qem.py; exact vertices)
set -eo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; B=$W/build/$1; mkdir -p $B $W/tmp; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=6
$PY $S/thin.py $W/before/source_mm8_m428.glb $S/cfg/$1.json $B/thin.glb $B/w.npz; $PY $S/qem.py $B/thin.glb M428 $B/tris.npz $2 --weights $B/w.npz $QEM
for t in ${2//,/ }; do $PY $S/write_lod.py $3 $W/cand/$4$t.glb M428 --set 1=$B/tris.npz:$t | grep "LOD1 "; done
