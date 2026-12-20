#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
d=$p/work/s5
out=$p/review/s5
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [[ $# == 0 ]]; then set -- safe 9500 8500 7500; fi
for t in "$@"; do
    "$r/tools/heavy.sh" 8 python3 "$s/reduction/texture_drift.py" "$t" > "$out/drift_$t.txt"
    "$r/tools/heavy.sh" 8 python3 "$p/../claude_shared/reduction_uv_audit.py" "$d/$t.glb" "$p/work/s4c/reviewed.glb" --json "$out/uv_$t.json" > "$out/uv_$t.txt"
    head -2 "$out/uv_$t.txt"
done
