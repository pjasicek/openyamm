#!/usr/bin/env bash
# rob_soldier candidate from the composed tier paints (after compose_tier.py per tier):
#   regions + ramps per tier, per-tier head masks + ramps, final maps with gutter fill, apply (body layout, then the
#   head layout; LOD1, far maps of the default tier), per-tier body and head materials, tier A's AttackThrust grafted on, export, viewer.
# Usage: scripts/build_candidate.sh "<tiers with paints, e.g. c or a b c>" <a prefix tier> <b prefix tier> <c prefix tier>
#   e.g. build_candidate.sh "c" c c c   (C-only preview: every tier shows C's paint)
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude
TIERS=$1; TA=$2; TB=$3; TC=$4
cd "$P"
for t in $TIERS; do python3 scripts/tier_regions.py "$t" | tail -4; done
# per-tier head paints (2026-12-11; compose_head.py per tier first): mask and ramps, final maps
for t in a b c; do python3 scripts/head_tier_regions.py $t | tail -1; done
python3 scripts/finalize_maps.py $TIERS | tail -1
python3 scripts/finalize_head.py a b c | tail -1
cd "$P/scripts"
python3 apply.py ../work/before_texpass/mm6_gua.glb "../textures/rob_${TA}_final" ../work/applied_body.glb | tail -3
# the head layout and tier A's head maps (texpass_head.json: Guard #1, work/uv_head1.npz, LOD1 head projected)
TEXPASS=texpass_head.json python3 apply.py ../work/applied_body.glb ../textures/rob_head_a_final ../work/applied.glb | tail -3
python3 add_tiers.py ../work/applied.glb ../work/tiers.glb a=textures/rob_${TA}_final b=textures/rob_${TB}_final \
    c=textures/rob_${TC}_final heads=a:a,b:b,c:c
# tier A's spear thrust (scripts/thrust/build_thrust.sh; the accepted version is copied to work/thrust/thrust_accepted.glb)
python3 ../../claude_shared/graft_clips.py ../work/tiers.glb ../work/thrust/thrust_accepted.glb ../work/tiers_thrust.glb \
    --clip AttackThrust | tail -1
cp ../work/tiers_thrust.glb ../export/rob_soldier.glb
cd "$P"
python3 scripts/viewer_rob.py export/rob_soldier.glb a=export/rob_soldier_spear.glb b=export/rob_soldier_glaive.glb \
    c=export/rob_soldier_glaive.glb | tail -2
sha256sum export/rob_soldier.glb export/rob_soldier_spear.glb
