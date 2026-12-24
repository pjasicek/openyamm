#!/usr/bin/env bash
# gate.sh [clip ...]: gate.py for all clips at the same time
S=$(dirname "$(realpath "$0")"); V=$S/../../claude_shared/gltf_venv/bin/python; C=("$@"); [[ ${#C[@]} == 0 ]] && C=(Standing Walking Jog Sprint Attack Hit Fidget Death); export OPENBLAS_NUM_THREADS=2
for c in "${C[@]}"; do $V $S/gate.py $c > $S/../work/logs/gate_$c.log 2>&1 & done; wait; for c in "${C[@]}"; do cat $S/../work/logs/gate_$c.log; done
