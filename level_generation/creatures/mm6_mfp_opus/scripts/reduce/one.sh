#!/usr/bin/env bash
# one.sh <level> <tag> <json file> ...: collapses one level only, no bake, for quick comparison with layers.py
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; k=$1; shift
while (($#)); do W=$P/work/reduce/$1; mkdir -p $W; for s in LOD1 LOD2 LOD3 S0 S1 S2 S3; do [[ $s != $k && ! -e $W/$s.npz ]] && cp $P/work/reduce/i/$s.npz $W/; done; LOD_ONLY=1 LOD_DIR=$W LOD_OUT=$W.glb LOD_SET="$(cat $2)" bash $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py $k > $P/work/logs/one_$1.log 2>&1 & shift 2; done; wait
