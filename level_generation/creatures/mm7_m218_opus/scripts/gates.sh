#!/usr/bin/env bash
# gates.sh [clip ...]: gate.py for every clip at the same time, one log each in work/logs/gate_<clip>.txt, FAIL lines printed at the end.
D=$(dirname "$(realpath "$0")"); P=$(dirname "$D"); V=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1; mkdir -p "$P/work/logs"
C=("$@"); [ ${#C[@]} -eq 0 ] && C=(stand walk run sprint attack hit fidget death dead)
for k in "${C[@]}"; do "$V" "$D/gate.py" "$k" -v > "$P/work/logs/gate_$k.txt" 2>&1 & done; wait
for k in "${C[@]}"; do grep -h "FAIL \|attack: \|Error" "$P/work/logs/gate_$k.txt"; done; grep -h "^gate:" "$P"/work/logs/gate_*.txt | sort | uniq -c
