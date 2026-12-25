#!/usr/bin/env bash
# build.sh <tag> LOD3=900[,S3=350...]: a candidate with other budgets -> work/reduce/cand/<tag>/mm6_dwa1.glb; levels not named keep their triangles from FROM= (work/before_reduce/lod). BAKE=3 makes new textures for these levels only, the others stay on LOD0's UVs (trials)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; D=$P/work/reduce; t=$1; K=$D/cand/$t; mkdir -p $K/lod; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2; F=${FROM:-$P/work/before_reduce/lod}
for k in LOD1 LOD2 LOD3 S0 S1 S2 S3; do [[ ,$2 == *,$k=* ]] || cp -p $F/$k.npz $K/lod/; done; cp $F/vertices.sha256 $K/lod/; r=(); for q in ${2//,/ }; do r+=(${q%%=*}); done
LOD_SRC=$D/lod0.glb LOD_DIR=$K/lod LOD_OUT=$K/mm6_dwa1.glb LOD_SET=$2 LOD_BAKE=${BAKE:-2,3} $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py "${r[@]}" > $K/build.log 2>&1 || { echo FAILED; tail -5 $K/build.log; exit 1; }
grep -E "^LOD[123] [0-9]|^S[0-3] [0-9]|from the grids|WROTE" $K/build.log | cut -c1-600
