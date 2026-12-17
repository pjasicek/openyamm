#!/usr/bin/env bash
# One full soldier emblem round: polish_emblem.py on the installed source -> LOD0 images put + far maps re-transferred
# -> head far maps restored -> export/rob_soldier_v4.glb, viewer (candidate), check_viewer, emblem cameras.
# Usage: full_round.sh <tag>
set -euo pipefail
tag=$1
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier
bash "$R/scripts/try_emblem.sh" "$tag" | grep -v "^/home" | cut -c1-400
bash "$R/scripts/build_candidate.sh" "$tag" | grep -v "^PUT\|same$" | cut -c1-200
bash "$R/scripts/keep_head_far_maps.sh" "$tag" | tail -3
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/work/polish/candidate_viewer.sh "$tag" \
  | grep "WINDING\|CHECK_VIEWER\|failed\|SHOTS\|rc "
echo "FULL_ROUND_DONE $tag"
