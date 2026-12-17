#!/usr/bin/env bash
# Candidate from the composed tier paints (compose_tier.py per tier, after any texture edit):
#   regions + ramps per painted tier, final maps (gutter fill last), apply (tier A's maps in the shared slots, far maps
#   of tier A), per-tier materials and variants, export, viewer.
# Outlaw 2026-12-11: per-tier head paints (compose_head.py per tier first; head_tier_regions.py + finalize_head.py
# here, the TEXPASS=texpass_head.json apply.py pass, add_tiers.py heads=), the hands toned per tier beforehand
# (hands_tone.py on rob_<t>_raw_graded.png), the built-in daggers dropped (drop_old_daggers.py: the dagger prop
# export/rob_outlaw_dagger.glb replaces them). Grip audit 2026-12-11: the thumb held on the dagger grip while the
# daggers show (thumb_hold.py with thumb_delta.json from thumb_solve.py; Attack, Attack2, AttackRanged R; Attack,
# Attack2 L). Step 4 (no cloak on A and B): LOD1's body rebuilt from LOD0 on the new layout (lod1_rebuild.py,
# MeshLab texture-aware collapse with the chart borders locked: no LOD1 face off its chart). The hidden cape
# (hide_cape_ab.py) comes after the far-LOD repair (work/step4_build.sh).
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
python3 scripts/head_tier_regions.py a b c | tail -3
python3 scripts/finalize_head.py a b c | tail -1
ARGS=""
L=(a b c)
i=0
for pt in "$@"; do ARGS="$ARGS ${L[$i]}=textures/rob_${pt}_final"; i=$((i + 1)); done
cd "$P/scripts"
python3 apply.py "../$BEFORE" "../textures/rob_$1_final" ../work/applied_body.glb | tail -2
TEXPASS=texpass_head.json python3 apply.py ../work/applied_body.glb ../textures/rob_head_a_final ../work/applied.glb | tail -3
python3 add_tiers.py ../work/applied.glb ../work/tiers.glb $ARGS heads=a:a,b:b,c:c | tail -6
python3 drop_old_daggers.py ../work/tiers.glb ../work/tiers_nodaggers.glb | tail -5
python3 thumb_hold.py ../work/tiers_nodaggers.glb ../work/tiers_thumb.glb R:Attack,Attack2,AttackRanged L:Attack,Attack2 \
    --delta ../thumb_delta.json | tail -1
"$P/../claude_shared/meshlab_venv/bin/python" lod1_rebuild.py ../work/tiers_thumb.glb ../work/tiers_lod1.glb --tex=1.0 \
    | tail -2
cp ../work/tiers_lod1.glb "../export/rob_${FAM}.glb"
cd "$P"
python3 scripts/viewer_rob.py "export/rob_${FAM}.glb" $PROPS | tail -1
sha256sum "export/rob_${FAM}.glb"
