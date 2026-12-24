#!/usr/bin/env bash
# build.sh <name> <LOD_SET> [<PROP_SET json> <sides of the scabbard tube>]: a candidate of all far levels from work/lod0.glb -> work/reduce/cand/<name>/. Levels not named keep their triangle choice of work/lod. Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; n=$1; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; B=$P/work/reduce/build/$n; O=$P/work/reduce/cand/$n; mkdir -p $B $O; export TMPDIR=$P/work/reduce/tmp LOD_DIR=$B LOD_OUT=$O/mm8_m656.glb PROP_OUT=$O OPENBLAS_NUM_THREADS=2
for k in LOD1 LOD2 LOD3 S0 S2 S3; do [[ ,$2 == *,$k=* ]] || cp $P/work/lod/$k.npz $B/$k.npz; done
LOD_SET=$2 LOD_KEEP=${KEEP:-} $P/../opus_wave/heavy3.sh 8 $PY $P/scripts/lods.py > $B/lods.log 2>&1; grep "^LOD[1-3] [0-9]\|^S[0-3] [0-9]\|WROTE" $B/lods.log
if [[ -n ${3:-} ]]; then PROP_SET=$3 TUBE=${4:-6} $PY $P/scripts/props_glb.py | grep " LOD"; else cp $P/work/reduce/before/source_mm8_m656_sword.glb $O/mm8_m656_sword.glb; cp $P/work/reduce/before/source_mm8_m656_scabbard.glb $O/mm8_m656_scabbard.glb; fi
