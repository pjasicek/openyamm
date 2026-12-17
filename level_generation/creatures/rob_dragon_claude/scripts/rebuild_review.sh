#!/usr/bin/env bash
# Dragon: build through heavyslot, then every gate and review step (rob_hydra_claude/scripts/review.sh, shared by
# this worker's families).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_dragon_claude
$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 8 bash $p/scripts/build.sh > $p/work/build/build.log 2>&1
echo "build exit $?"
VIEWER_CAP=12 bash $repo/level_generation/creatures/rob_hydra_claude/scripts/review.sh dragon \
  $repo/assets_source/worlds/mm7/models/mm7_m182.glb abcdef Walking 4aefe22423d645848f482e21c3809183
