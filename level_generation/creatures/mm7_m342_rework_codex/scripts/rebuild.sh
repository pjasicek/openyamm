#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
project="$PWD";repo=$(cd ../../.. && pwd)
slot="$repo/output/xeen_model_remake/heavyslot.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
mkdir -p work/tmp work/control export review/gates integration
scripts/bl.sh hand_lods.py
"$slot" 4 bash -ec '
 python3 ../mm6_pfem_rebuild_claude/scripts/mirror_glb.py ../mm9_peasantf8_claude/source/mm9_lib/pfemale.glb work/pfemale.glb
 python3 scripts/hand_paint.py
 python3 scripts/rig.py
 python3 scripts/control.py
 python3 scripts/motion.py "$1"
' build "${1:-export/mm7_m342.glb}"
