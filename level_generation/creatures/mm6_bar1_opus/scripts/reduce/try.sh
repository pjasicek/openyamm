#!/usr/bin/env bash
# try.sh <tag> <json file with LOD_SET> [levels to collapse]: candidate in work/reduce/<tag>/ -> work/reduce/<tag>.glb; triangle lists already in the folder stay. ONLY=1: collapse without the bake
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; export TMPDIR=$P/work/reduce/tmp SUPERSAMPLE=${SS:-2} LOD_DIR=$P/work/reduce/$1 LOD_OUT=$P/work/reduce/$1.glb LOD_SET="$(cat "$2")" LOD_ONLY=${ONLY:-}; t=$1; shift 2
bash $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py "$@" > $P/work/logs/try_$t.log 2>&1; echo "$t exit $?"; grep -v "flat\|TRANSF\|UNWR\|APPL\|start\|baked" $P/work/logs/try_$t.log | cut -c1-600
