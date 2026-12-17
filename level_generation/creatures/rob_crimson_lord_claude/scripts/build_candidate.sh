#!/usr/bin/env bash
# Candidate from the composed tier paints (compose_tier.py per tier, after any texture edit):
#   regions + ramps per painted tier, final maps (gutter fill last), apply (tier A's maps in the shared slots, far maps
#   of tier A), per-tier materials and variants, export, viewer.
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
ARGS=""
L=(a b c)
i=0
for pt in "$@"; do ARGS="$ARGS ${L[$i]}=textures/rob_${pt}_final"; i=$((i + 1)); done
cd "$P/scripts"
python3 apply.py "../$BEFORE" "../textures/rob_$1_final" ../work/applied.glb | tail -2
python3 add_tiers.py ../work/applied.glb ../work/tiers.glb $ARGS | tail -2
# audit lane F2 (2026-12-12): Death/Dead corpse keys (scripts/corpse_fix.sh)
bash corpse_fix.sh ../work/tiers.glb "../export/rob_${FAM}.glb"
cd "$P"
python3 scripts/viewer_rob.py "export/rob_${FAM}.glb" $PROPS | tail -1
sha256sum "export/rob_${FAM}.glb"
