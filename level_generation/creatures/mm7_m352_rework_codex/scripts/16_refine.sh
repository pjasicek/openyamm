#!/usr/bin/env bash
# Called in one 16 GB slot. Only Blender uses four threads.
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
../claude_shared/meshlab_venv/bin/python scripts/07_paint.py >work/07_paint.log
python3 scripts/05_body.py --textured
scripts/06_motion.sh >work/06_motion.log
scripts/09_build.sh >work/09_build.log
scripts/10_finalize.sh
