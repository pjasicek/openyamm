#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
w=$p/work/s4
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
bash "$s/step.sh" materials4
bash "$s/step.sh" export4
python3 -W ignore "$r/tools/prepare_actor_glb.py" "$w/paint.glb" "$w/base.glb"
python3 "$p/../claude_shared/region_variants.py" "$w/base.glb" "$w/near.glb" "$p/textures/s4/m406_ramps.json"
