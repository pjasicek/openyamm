#!/usr/bin/env bash
# clips.sh [clip ...]: Standing first, then the named clips (default: all) at the same time, then one work/clips.npz. Logs in work/logs/clip_<name>.log
S=$(dirname "$(realpath "$0")"); V=$S/../../claude_shared/gltf_venv/bin/python; L=$S/../work/logs; C=("$@"); [[ ${#C[@]} == 0 ]] && C=(Standing Walking Jog Sprint Attack Hit Fidget Death); export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
one() { ONLY=$1 $V $S/clips.py > $L/clip_$1.log 2>&1 || echo "FAIL $1"; }
[[ " ${C[*]} " == *" Standing "* ]] && one Standing
for c in "${C[@]}"; do [[ $c == Standing ]] || one $c & done; wait
for c in "${C[@]}"; do tail -3 $L/clip_$c.log | cut -c1-${W:-230}; done; $V $S/cloth.py
