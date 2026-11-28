#!/usr/bin/env bash
# Close-ups of a candidate GLB per tier: kc_apply (kc_build_local.py) -> baked tier GLBs (viewer_tiers.py) ->
# glb_close.py. Usage: scripts/tier_close.sh <glb> <label> [tiers, default cerberus] -> review/glbclose/<label>_<tier>_*
set -euo pipefail
cd "$(dirname "$0")/.."
glb=$1; label=$2; tiers=${3:-cerberus}
mkdir -p work/kc_$label/export work/kc_${label}_out
cp "$glb" work/kc_$label/export/hh_cerberus.glb
python3 scripts/kc_build_local.py work/kc_$label/export work/kc_${label}_out > /dev/null
python3 scripts/viewer_tiers.py work/kc_${label}_out/hh_cerberus.glb $label work/tiers > /dev/null
items=""
for t in ${tiers//,/ }; do items="$items${items:+,}${label}_$t=work/tiers/hh_cerberus_${label}_$t.glb"; done
scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
  -P scripts/glb_close.py -- "$items" 2>&1 | grep -E "GLBCLOSE|Error" || true
