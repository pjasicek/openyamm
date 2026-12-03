#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
mkdir -p work/near9258
cp work/reduced.glb work/chart2.npy review/chart2.json review/reduction.json work/near9258
python3 scripts/contacts.py
python3 scripts/continuity.py
python3 scripts/geometry.py
python3 scripts/frag_limit.py
python3 scripts/lod_checks.py
python3 - <<'PY'
import json
r=json.load(open('review/lods.json'))['drift']
print('near trial drift',max(x['p99_mm'] for x in r),max(x['max_mm'] for x in r),min(x['min_iou'] for x in r))
PY
