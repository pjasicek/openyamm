#!/usr/bin/env bash
# Review viewer of the installed source assets_source/engine/models/rob_fire_elemental.glb (byte-identical to
# export/rob_fire_elemental.glb): one variant-resolved copy per tier (viewer_variant.py), the page
# (make_viewer.py, atomic writes) plus review-only copies without the flames (strip_flames.py), then
# run_creature_review.py check (check_viewer.mjs).
# Usage: scripts/viewer_fe.sh <revision>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
W="$here/work/viewer"
mkdir -p "$W"
for t in a b c; do
  python3 "$here/scripts/viewer_variant.py" "$repo/assets_source/engine/models/rob_fire_elemental.glb" rob_$t \
    "$W/rob_fire_elemental_$t.glb"
done
for t in a b c; do
  python3 "$here/scripts/strip_flames.py" "$W/rob_fire_elemental_$t.glb" "$W/rob_fire_elemental_${t}_body.glb"
done
python3 "$here/scripts/make_viewer.py" "$1" a="$W/rob_fire_elemental_a.glb" b="$W/rob_fire_elemental_b.glb" \
  c="$W/rob_fire_elemental_c.glb" a_body="$W/rob_fire_elemental_a_body.glb" b_body="$W/rob_fire_elemental_b_body.glb" \
  c_body="$W/rob_fire_elemental_c_body.glb"
python3 "$repo/tools/run_creature_review.py" --project "$here" --token 01a1d8d70ec646c495c233c6f143ae40 check 2>&1 | tail -15
