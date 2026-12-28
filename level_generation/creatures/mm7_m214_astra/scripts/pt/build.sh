#!/usr/bin/env bash
# build.sh [paint] [sets ...]: painted pictures -> texels -> maps -> work/cand/mm7_m214.glb (near model only). "paint" also projects and merges again (all sets or the named ones); without it only the grade (tune.json) and the GLB.
set -eu; trap 'echo BUILD FAILED line $LINENO' ERR
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m214_astra; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; export OMP_NUM_THREADS=${T:-6} OPENBLAS_NUM_THREADS=${T:-6} TMPDIR=$P/work/tmp
if [ "${1:-}" = paint ]; then shift; S=${*:-face hair vest arms hands guards trousers pockets feet bow quiver arrows arrow feathers small}
    for s in $S; do $PY $P/scripts/pt/project.py $s > $P/work/pt/logs/project_$s.txt 2>&1 & while [ $(jobs -rp | wc -l) -ge 4 ]; do wait -n; done; done; wait; for s in $S; do cat $P/work/pt/logs/project_$s.txt; done; $PY $P/scripts/pt/merge.py; fi
$PY $P/scripts/pt/compose.py Head & $PY $P/scripts/pt/compose.py Body & wait; $PY $P/scripts/pt/compose.py ramps
mkdir -p $P/work/cand; $PY $P/scripts/clay.py $P/work/cand/mm7_m214.glb lod0 | tail -3; $PY $P/scripts/texture_quality.py $P/work/cand/mm7_m214.glb | grep -v "^  "
