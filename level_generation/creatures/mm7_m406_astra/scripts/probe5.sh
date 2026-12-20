#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
d=$p/work/s5
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run() { "$r/tools/heavy.sh" 8 python3 "$@"; }
run "$s/ladder5.py" probe
run "$s/export5.py"
for t in safe 9500; do
    run "$s/reduction/texture_drift.py" "$t" > "$d/drift_probe_$t.txt"
    cp "$p/review/s5/drift_$t.json" "$d/drift_probe_$t.json"
    run "$p/../claude_shared/reduction_uv_audit.py" "$d/$t.glb" "$p/work/s4c/reviewed.glb" --json "$d/uv_probe_$t.json" > "$d/uv_probe_$t.txt"
done
run "$s/reduction/drift_lock.py" "$d/keep_5.npy" "$d/locked.npy" safe 9500
"$r/tools/heavy.sh" 8 "$p/../claude_shared/meshlab_venv/bin/python" -IB "$s/reduction/decimate_tex.py" portrait
run "$s/ladder5.py"
run "$s/export5.py"
