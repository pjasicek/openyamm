#!/usr/bin/env bash
# whole.sh <far plan name> <result name>: far levels from the plan, near levels (LOD1 near3:4400, LOD0 stays as installed unless N0=<npz>:<count>), unseen triangles out, shadow shapes -> work/reduce/<result>/cand.glb
set -e; P=$(realpath "$(dirname "$0")/../.."); W=$P/work/reduce; D=$P/scripts/reduce; H=$P/../opus_wave/heavy3.sh; PY=$P/../claude_shared/gltf_venv/bin/python
[[ -f $W/$1/baked.glb && $W/$1/baked.glb -nt $W/$1/plan.json ]] || $H 6 bash $D/far.sh $1 $W/$1/plan.json
bash $D/combine.sh $2.all $1 near3:4400 ${N0:-}; $H 5 $PY $D/leaks.py $W/$2.all/cand.glb $W/$2.all/cand.glb 1:.2 2:.5 3:.45; $H 5 $PY $D/unseen.py $W/$2.all/cand.glb $W/$2.all/unseen.npz 123 3; mkdir -p $W/$2
$PY $D/finish.py $W/$2.all/cand.glb $W/$2.all/unseen.npz $W/$2/cand.glb shadow=1,2,3,3@$W/d/cand.glb
