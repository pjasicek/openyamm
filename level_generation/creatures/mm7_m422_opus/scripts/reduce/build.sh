#!/usr/bin/env bash
# build.sh <name> <budget json: part -> [LOD1, LOD2, LOD3]> [levels, default "1 2 3"]: a candidate -> work/reduce/cand/<name>/{lod*, mm7_m422.glb}. Parts not named and levels not named keep the installed triangles. Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; O=$P/work/reduce/cand/$1; mkdir -p $O; B=$P/work/reduce/before; export TMPDIR=$P/work/reduce/tmp LOD_DIR=$O OPENBLAS_NUM_THREADS=1; cp $B/lod/* $O/; l=(); for i in ${3:-1 2 3}; do l+=(l=$i); done
LOD_FROM=$B/lod $P/../opus_wave/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/lods.py "budget=$2" ${l[@]} > $O/lods.log 2>&1 || { tail -5 $O/lods.log; exit 1; }
grep "^LOD\|read\|atlas" $O/lods.log | cut -c1-150; $P/../claude_shared/gltf_venv/bin/python -B $P/scripts/assemble.py $P/work/lod0.glb $O/mm7_m422.glb
