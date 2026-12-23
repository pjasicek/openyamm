#!/usr/bin/env bash
# last.sh <project folder> <cand.glb> <out.glb> <shadow spec for finish.py, e.g. 1,2,3,3@x.glb>: triangles of LOD1 to LOD3 that no clip shows go, shadow meshes come from lower levels (tucked), and their UV and normal doubles become one
# (opus_wave/merge_shadow_doubles.py). LOD0 stays byte for byte.
set -euo pipefail; H=$(realpath "$(dirname "$0")"); C=$H/../../..; export REDUCE_PROJECT=$(realpath $1); PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; O=${3%.glb}
$C/opus_wave/heavy3.sh 5 $PY $H/unseen.py $2 $O.unseen.npz 123 3 | tail -1; $C/lod_repair_claude/venv/bin/python -W ignore $H/finish.py $2 $O.unseen.npz $O.fin.glb shadow=$4 | tail -2; $PY $C/opus_wave/merge_shadow_doubles.py $O.fin.glb $3
