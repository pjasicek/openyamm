#!/usr/bin/env bash
# Candidate from the composed tier paints (compose_tier.py per tier, after any texture edit):
#   regions + ramps per painted tier, final maps (gutter fill last), apply (tier A's maps in the shared slots, far maps
#   of tier A), per-tier materials and variants, export, viewer.
#   Head set (2026-12-11, once compose_head.py has run for a b c): per-tier head masks and ramps, final head maps, then
#   TEXPASS=texpass_head.json apply.py puts tier A's head maps on TrogHead (base layout kept, uv_head_keep.npz) and
#   add_tiers.py heads=a:a,b:b,c:c gives TrogHead_B/C theirs.
#   Spear (rob.json spear_params): spear_build.py adds the Spear socket under Bip02 R Hand, closes the right claw
#   (Standing's finger pose held in every clip) and writes props/rob_troglodyte_spear.glb; spear_paint.py repaints
#   its shaft dark brown with a red binding (Maestro's).
# Usage: scripts/build_candidate.sh "<painted tiers, e.g. a or a b>" <prefix tier for a> <for b> [<for c>]
#   e.g. build_candidate.sh "a" a a   (A-only preview: tier B shows A's paint)
set -euo pipefail
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$P"
FAM=$(python3 -c "import json;print(json.load(open('rob.json'))['family'])")
BEFORE=$(python3 -c "import json;print(json.load(open('rob.json'))['before_glb'])")
PROPS=$(python3 -c "import json;print(' '.join(f'{t}={p}' for t,p in json.load(open('rob.json'))['viewer_props'].items()))")
TIERS=$1; shift
for t in $TIERS; do python3 scripts/tier_regions.py "$t" | tail -1; done
python3 scripts/finalize_maps.py $TIERS | tail -1
HEAD=0
if [ -f textures/rob_head_a_raw_graded.png ] && [ -f textures/rob_head_b_raw_graded.png ] \
    && [ -f textures/rob_head_c_raw_graded.png ]; then
  HEAD=1
  for t in a b c; do python3 scripts/head_tier_regions.py $t | tail -1; done
  python3 scripts/finalize_head.py a b c | tail -1
fi
ARGS=""
L=(a b c)
i=0
for pt in "$@"; do ARGS="$ARGS ${L[$i]}=textures/rob_${pt}_final"; i=$((i + 1)); done
cd "$P/scripts"
if [ $HEAD = 1 ]; then
  python3 apply.py "../$BEFORE" "../textures/rob_$1_final" ../work/applied_body.glb | tail -2
  TEXPASS=texpass_head.json python3 apply.py ../work/applied_body.glb ../textures/rob_head_a_final ../work/applied.glb \
      | tail -3
  ARGS="$ARGS heads=a:a,b:b,c:c"
else
  python3 apply.py "../$BEFORE" "../textures/rob_$1_final" ../work/applied.glb | tail -2
fi
python3 add_tiers.py ../work/applied.glb ../work/tiers.glb $ARGS | tail -8
cd "$P"
SPEAR=$(python3 -c "import json;print(json.load(open('rob.json')).get('spear_params', ''))")
if [ -n "$SPEAR" ]; then
  python3 scripts/spear_build.py work/tiers.glb "export/rob_${FAM}.glb" "props/rob_${FAM}_spear.glb" "$SPEAR" \
      | grep -E "centre|socket" | cut -c1-200
  python3 scripts/spear_paint.py "props/rob_${FAM}_spear.glb"   # Maestro's dark shaft and red binding
else
  cp work/tiers.glb "export/rob_${FAM}.glb"
fi
python3 scripts/viewer_rob.py "export/rob_${FAM}.glb" $PROPS | tail -1
sha256sum "export/rob_${FAM}.glb"
