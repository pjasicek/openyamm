#!/usr/bin/env bash
# build.sh <name> <LOD_SET>: a candidate of the far levels from work/lod0.glb -> work/reduce/cand/<name>/ (KEEP = LOD_KEEP of lods.py). Levels not named keep their triangle choice of work/lod. The sword is copied. Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; n=$1; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; B=$P/work/reduce/build/$n; O=$P/work/reduce/cand/$n; mkdir -p $B $O; export TMPDIR=$P/work/reduce/tmp LOD_DIR=$B LOD_OUT=$O/mm8_m444.glb OPENBLAS_NUM_THREADS=2
for k in LOD1 LOD2 LOD3 S0 S2 S3; do [[ ,$2 == *,$k=* ]] || cp $P/work/lod/$k.npz $B/$k.npz; done
[[ ,$2 == *,S1=* ]] || cp $P/work/lod/S0.npz $B/S1.npz
LOD_SET=$2 LOD_KEEP=${KEEP:-} $P/../opus_wave/heavy3.sh 8 $PY $P/scripts/lods.py > $B/lods.log 2>&1; grep "^LOD[1-3] \|^S[0-3] \|WROTE" $B/lods.log
cp $P/work/reduce/before/source_mm8_m444_sword.glb $O/mm8_m444_sword.glb
