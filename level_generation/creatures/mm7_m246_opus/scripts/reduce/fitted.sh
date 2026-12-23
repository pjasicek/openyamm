#!/usr/bin/env bash
# fitted.sh <name>...: fit.py on finished far.sh results, then the clips and hip weights again -> work/reduce/<name>f/cand.glb
P=$(realpath "$(dirname "$0")/../.."); R=$P/work/reduce; PY=$P/../claude_shared/gltf_venv/bin/python; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3
for n in "$@"; do mkdir -p $R/${n}f; cp $R/$n/plan.json $R/${n}f/plan.json; $PY $P/scripts/reduce/fit.py $R/$n/lined.glb $R/$n/tucked.glb $R/${n}f/fitted.glb 2>&1 | grep -v Warn; flock $R/stance.lock $PY $P/scripts/stance_glb.py $R/${n}f/fitted.glb $R/${n}f/cand.glb 2>&1 | grep -v Warn | tail -3; done
