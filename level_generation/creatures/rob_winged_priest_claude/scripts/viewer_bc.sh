#!/usr/bin/env bash
# Review viewer with all three tiers from the installed sources (assets_source/engine/models, byte-identical to the
# exports): A with its crescents, B and C as variant-resolved copies (written atomically by make_viewer.py) of
# rob_winged_priest_bc.glb and its banner crescent (viewer_variant.py), then check_viewer.mjs.
# Usage: scripts/viewer_bc.sh <revision> [--build-only] (the batch installer checks its own viewer)
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
repo=/home/pjasicek/github/OpenYAMM
E="$repo/assets_source/engine/models"
W="$here/work/bc/viewer"
mkdir -p "$W"
for t in b c; do
  python3 "$here/scripts/viewer_variant.py" "$E/rob_winged_priest_bc.glb" rob_$t "$W/rob_winged_priest_$t.glb"
  python3 "$here/scripts/viewer_variant.py" "$E/rob_winged_priest_bc_crescent.glb" rob_$t "$W/rob_banner_crescent_$t.glb"
done
python3 "$here/scripts/make_viewer.py" "$1" \
  a="$E/rob_winged_priest.glb@$E/rob_winged_priest_crescents.glb" \
  b="$W/rob_winged_priest_b.glb@$W/rob_banner_crescent_b.glb" \
  c="$W/rob_winged_priest_c.glb@$W/rob_banner_crescent_c.glb"
if [[ ${2:-} != --build-only ]]; then
  python3 "$repo/tools/run_creature_review.py" --project "$here" --token "${CREATURE_TOKEN:?expected project lease token}" check 2>&1 | tail -15
fi
