#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
project=$PWD
repo=$(cd ../../.. && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR="$project/work/tmp"
scripts/bl.sh hand_lods.py
"$repo/output/xeen_model_remake/heavyslot.sh" 4 python3 "$repo/tools/creature_workspace.py" run --project "$project" -- bash -es -- "$project" "${1:-export/mm7_m372.glb}" <<'FIT'
cd "$1"
mkdir -p work/rebuild
python3 ../mm6_pfem_rebuild_claude/scripts/mirror_glb.py ../mm9_peasantf1_claude/source/mm9_lib/pfemale.glb work/pfemale.glb
python3 scripts/hand_paint.py
python3 scripts/rig.py
python3 scripts/control.py
python3 scripts/motion.py work/rebuild/body-motion.glb
python3 scripts/finish-keys.py apply work/rebuild/body-motion.glb work/rebuild/first-review.glb
python3 scripts/finalize_revision.py apply work/rebuild/first-review.glb "$2"
FIT
