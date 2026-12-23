#!/usr/bin/env bash
# lod1.sh <cfg> <base candidate.glb> <out.glb>: LOD1 with the "lod1" settings of cfg/<cfg>.json, normals, stitch and lift as in scripts/lods.sh, put into the base file
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$W/tmp RED=$S/cfg/$1.json; B=$W/build/$1; mkdir -p $B $W/cand
bl() { if [[ -d $HOME/oyamm-blender ]]; then /snap/bin/blender "$@"; else $P/scripts/shim/blender "$@"; fi; }
bl --background --factory-startup --threads 6 --python-exit-code 1 --python $S/red_lod1.py -- $P/work/lod0.glb $B/lods.glb --mesh-node M424 > $B/lod1.txt 2>&1 || { tail -5 $B/lod1.txt; exit 1; }
grep "LOD tri\|KEPT" $B/lod1.txt || true; python3 -B $P/scripts/lod_variants.py $B/lods.glb
$PY $P/scripts/lod1_normals.py $B/lods.glb M424 --normals; $PY $P/scripts/stitch_lod1.py $B/lods.glb M424; $PY $P/scripts/lod1_normals.py $B/lods.glb M424 --lift
$PY $S/splice1.py $2 $B/lods.glb M424 $3
