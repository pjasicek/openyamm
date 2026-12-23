#!/usr/bin/env bash
# combine.sh <name> <far result> <near npz>:<count for LOD1> [<near npz>:<count for LOD0>]: near levels into the baked file of a far.sh result, then lining, tuck, fit, clips -> work/reduce/<name>/cand.glb
set -euo pipefail; P=$(realpath "$(dirname "$0")/../.."); R=$P/work/reduce; D=$P/scripts/reduce; PY=$P/../claude_shared/gltf_venv/bin/python; O=$R/$1; mkdir -p $O; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3; exec 3>&1 > $O/log.txt 2>&1; trap 'tail -5 $O/log.txt >&3' ERR
g=$R/$2/baked.glb; $PY $D/put_near.py $g $R/${3%:*}.npz ${3#*:} 1 $O/baked.glb; [[ ${4:-} ]] && $PY $D/put_near.py $O/baked.glb $R/${4%:*}.npz ${4#*:} 0 $O/baked.glb
$PY $P/scripts/line.py $O/baked.glb $O/lined.glb; $PY $P/scripts/tuck.py $O/lined.glb $O/tucked.glb; $PY $D/fit.py $O/lined.glb $O/tucked.glb $O/fitted.glb; flock $R/stance.lock $PY $P/scripts/stance_glb.py $O/fitted.glb $O/cand.glb; exec >&3 2>&1; grep "lining\|SAME" $O/log.txt | cut -c1-160
