#!/usr/bin/env bash
# whole.sh <far name> <LOD1 count> <result> [near npz]: far levels of far.sh, fitted to LOD0's surface, LOD1 from near.py, on the installed file (its clips and LOD0) -> work/reduce/<result>/cand.glb (shadows still copies of the colour levels)
set -euo pipefail; P=$(realpath "$(dirname "$0")/../.."); W=$P/work/reduce; T=$P/../mm7_m246_opus/scripts/reduce; V="$P/../lod_repair_claude/venv/bin/python -W ignore"; export REDUCE_PROJECT=$P TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3; O=$W/$3; mkdir -p $O; cd $P/../lod_repair_claude
$V $T/fit.py work/m312_red_$1/mm7_m312/r18_9.glb $W/$1/far.glb $O/fit.glb 2>&1 | grep FIT; $V $T/put_near.py $O/fit.glb $W/${4:-near1}.npz $2 1 $O/near.glb > /dev/null; $V $T/base.py $O/near.glb $W/before/mm7_m312.glb $O/cand.glb | tail -1
