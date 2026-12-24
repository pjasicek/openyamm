#!/usr/bin/env bash
# bake_all.sh: normals, material numbers and occlusion of both sets in shards, joined and cleaned; material maps; renders for the paint-over.
set -euo pipefail
D=$(dirname "$(realpath "$0")"); P=$D/..; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"
[[ ${1:-} == rest ]] || LIMIT=3000 GB=8 bash $D/par.sh "bake.py Body 0/3" "bake.py Body 1/3" "bake.py Body 2/3" "bake.py Head 0/1"
LIMIT=3000 GB=8 bash $D/par.sh "bake.py Body ao" "bake.py Head ao"
$PY $D/bake_join.py Body 3; $PY $D/bake_join.py Head 1
for s in Head Body; do $PY $D/clean_normal.py $s; $PY $D/matcol.py $s; done; $PY $D/sword_maps.py
