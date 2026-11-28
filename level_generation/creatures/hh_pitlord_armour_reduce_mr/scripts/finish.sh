#!/usr/bin/env bash
# Final exports from a spec set: reduce (chart-guarded half-edge collapse + error-lock rounds) -> Blender LOD1-3 (project prop route) -> export/pl_<part>.glb (source
# materials and images) -> fit (installed placement) -> export/hh_pitlord_*.glb. Usage: finish.sh <set>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$here"
py=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/venv/bin/python
set=$1; mkdir -p export work/final
for part in ${PARTS:-horns pauldron bracer greave scythe}; do
    spec=$(python3 -c "import json; print(json.dumps(json.load(open('scripts/specs/$set.json'))['$part']))")
    tol=0.02; if [ $part = scythe ]; then tol=0.04; fi   # error-lock tolerance (part units): ~1 cm on the armour, ~1.9 cm on the 2 m scythe
    RED_LOCK_ERR=$tol RED_LOCK_ROUNDS=5 $py scripts/reduce.py $part final "$spec"
    /home/pjasicek/github/OpenYAMM/tools/heavy.sh 16 /snap/bin/blender -b --factory-startup --python scripts/blend_lods.py -- \
        work/${part}_final.npz work/final/${part}_lods.npz 2>&1 | grep -E "^LOD|Error" | tr '\n' ' '; echo
    python3 - "$part" <<'PY'
import sys; sys.path.insert(0, 'scripts')
import numpy as np
from glb_build import build
part = sys.argv[1]
d = np.load(f'work/{part}_final.npz'); l = np.load(f'work/final/{part}_lods.npz')
levels = [(d['verts'], d['faces'], d['wuv'])] + [(l[f'verts{k}'], l[f'faces{k}'], l[f'wuv{k}']) for k in (1, 2, 3)]
build(f'work/before/export/pl_{part}.glb', levels, f'export/pl_{part}.glb')
print('EXPORT', part, [len(x[1]) for x in levels])
PY
done
FIT_PARTS_DIR=export FIT_OUT_DIR=export python3 scripts/fit_parts.py scripts/fit_pitlord.json
