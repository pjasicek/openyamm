#!/usr/bin/env bash
# cloak.sh sim|fit|settle [clip ...]: sim = clips and cloth over every clip (or the clips named), then fit; fit = joints and weights; settle = nothing through the cloak, every clip a process of its own, then joined.
# Run each through any.sh (a server job is cut after 30 min). work/cloth and work/rays.so are built from cloth.cpp and rays.cpp (their first lines say how).
set -e; P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; L=$P/work/logs; W=$1; shift
if [[ $W == sim ]]; then OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 $V $P/scripts/clips.py > $L/clips.log; grep -E "corpse|lifted|calm" $L/clips.log; $V $P/scripts/cloak_sim.py "$@" | grep -v "^sim_"; fi
if [[ $W == sim || $W == fit ]]; then
  export OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=5
  $V $P/scripts/cloak_fit.py 14 nopush | tail -1; $V $P/scripts/cloak_push.py reset; $V $P/scripts/cloak_fit.py 5 warm | tail -1; cp $P/work/clips.npz $P/work/sim/fit_clips.npz
fi
if [[ $W == settle ]]; then
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; C=("$@"); [[ ${#C[@]} == 0 ]] && C=(Attack2 Attack Death Hit AttackRanged Fidget Walk2 Jog Running Standing); r=0
  for c in "${C[@]}"; do $V $P/scripts/cloak_settle.py part=$c rounds=${R:-30} step=${STEP:-.5} fit=${FIT:-3} > $L/settle_$c.log 2>&1 & done; wait
  for c in "${C[@]}"; do cat $L/settle_$c.log | cut -c1-330; done; $V $P/scripts/cloak_settle.py join
fi
