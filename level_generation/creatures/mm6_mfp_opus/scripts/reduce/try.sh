#!/usr/bin/env bash
# try.sh <tag> <json of LOD_SET> [levels to copy from tag2 ...]: builds a candidate in work/reduce/<tag> -> work/reduce/<tag>.glb; triangle lists that are already in the folder stay
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; export TMPDIR=$P/work/reduce/tmp SUPERSAMPLE=${SS:-2} LOD_DIR=$P/work/reduce/$1 LOD_OUT=$P/work/reduce/$1.glb LOD_SET="$2"
bash $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py > $P/work/logs/try_$1.log 2>&1; echo "$1 exit $?"; grep -v "flat\|TRANSF\|UNWR\|APPL\|target\|start" $P/work/logs/try_$1.log | cut -c1-600
