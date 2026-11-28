#!/usr/bin/env bash
# One candidate set: every part reduced by scripts/specs/<set>.json, LOD0-only single-side GLBs and fitted add-ons in
# work/sets/<set>/ (no LODs yet; final exports come from finish.py). Usage: build_set.sh <set>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$here"
py=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/venv/bin/python
set=$1; out=work/sets/$set; mkdir -p $out
for part in horns pauldron bracer greave scythe; do
    spec=$(python3 -c "import json,sys; print(json.dumps(json.load(open('scripts/specs/$set.json'))['$part']))")
    $py scripts/reduce.py $part s$set "$spec"
    python3 - "$part" "$set" <<'PY'
import sys; sys.path.insert(0, 'scripts')
import numpy as np
from glb_build import build
part, s = sys.argv[1:3]
d = np.load(f'work/{part}_s{s}.npz')
build(f'work/before/export/pl_{part}.glb', [(d['verts'], d['faces'], d['wuv'])], f'work/sets/{s}/pl_{part}.glb')
PY
done
FIT_PARTS_DIR=$out FIT_OUT_DIR=$out python3 scripts/fit_parts.py scripts/fit_pitlord.json > /dev/null
echo "SET $set built"
