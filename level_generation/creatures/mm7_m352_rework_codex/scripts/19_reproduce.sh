#!/usr/bin/env bash
# From the frozen rig, actual walk3 donor and baked LOD asset. Run inside a heavy slot.
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/work/tmp"
scripts/06_motion.sh
python3 scripts/10_clearance.py work/r1_rebuilt.glb
python3 ../../../tools/normal_map_convention.py work/r1_rebuilt.glb
cmp export/mm7_m352.glb work/r1_rebuilt.glb
sha256sum export/mm7_m352.glb work/r1_rebuilt.glb
