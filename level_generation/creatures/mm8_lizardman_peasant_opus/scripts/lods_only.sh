#!/usr/bin/env bash
# lods_only.sh: rebuilds LOD1-3 from work/lod/lods.glb and shoots them (work/tmp/lodcrop0.png, lodcrop1.png)
P=$(dirname "$(dirname "$(readlink -f "$0")")"); export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4
LOD_CURVATURE_WEIGHT=8 LOD_CURVATURE_LEVELS=1,2 $P/../opus_wave/heavy3.sh 8 $P/../lod_repair_claude/venv/bin/python -B $P/scripts/build_far.py $P/work/lod/lods.glb $P/work/lod/far.glb | grep -v tone || exit 1
bash $P/scripts/bl.sh 6 lodshot.py $P/work/lod/far.glb $P/work/tmp/lods_big.png 1700 25 155 | tail -1; python3 $P/scripts/lodcrop.py $P/work/tmp/lods_big.png $P/work/tmp/lodcrop
