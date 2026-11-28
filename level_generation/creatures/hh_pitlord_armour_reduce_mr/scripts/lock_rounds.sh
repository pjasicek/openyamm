#!/usr/bin/env bash
# UV-escape lock rounds for one part of a spec set: reduce (with the lock group first) -> LOD0 GLB -> reduction_uv_audit
# -> lock the source faces around every escaping face -> again, up to N rounds or 0 escapes.
# Usage: lock_rounds.sh <set> <part> [rounds]   -> work/lock_<set>_<part>.npy, work/<part>_L<set>.npz
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$here"
py=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/venv/bin/python
set=$1; part=$2; rounds=${3:-4}
lock=work/lock_${set}_${part}.npy
for r in $(seq 1 "$rounds"); do
    spec=$(python3 -c "
import json, os
g = json.load(open('scripts/specs/$set.json'))['$part']
if os.path.exists('$lock'):
    g = [{'name': 'lock', 'faces': 'lock_${set}_${part}.npy', 'ratio': 1}] + g
print(json.dumps(g))")
    $py scripts/reduce.py $part L$set "$spec" | cut -c1-200
    python3 scripts/cand_glb.py $part L$set > /dev/null
    python3 ../claude_shared/reduction_uv_audit.py work/cand/pl_${part}_L$set.glb work/before/export/pl_$part.glb \
        --json work/uv_audit/L${set}_$part.json > /dev/null 2>&1
    n=$(python3 -c "import json; j=json.load(open('work/uv_audit/L${set}_$part.json')); print(next(iter(j['nodes'].values()))[0][0]['escaping'])")
    echo "ROUND $r $part escaping $n"
    [ "$n" = 0 ] && break
    python3 scripts/escapes.py work/uv_audit/L${set}_$part.json $part L$set --lock $lock
done
