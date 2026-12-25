#!/usr/bin/env bash
# build.sh <tag> [LOD=n,...]: a candidate with other budgets -> work/reduce/cand/<tag>/mm8_m460.glb; levels not named keep their triangles from work/lod (or FROM=<lod folder>), extra settings by environment (LOD_NEW, LOD_KEEP)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m460_opus; K=$P/work/reduce/cand/$1; mkdir -p $K/lod $P/work/tmp; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2
for k in LOD1 LOD2 LOD3 S0 S1 S2 S3; do [[ ,$2 == *,$k=* ]] || cp ${FROM:-$P/work/lod}/$k.npz $K/lod/; done
re=(); for q in ${2//,/ }; do re+=("${q%%=*}"); done
LOD_DIR=$K/lod LOD_OUT=$K/mm8_m460.glb LOD_SET=${2:-} $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py "${re[@]}"
