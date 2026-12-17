#!/usr/bin/env bash
# rob_serpentfly (Rise of Baa serpentflies, T route) from the installed MM9 dragonfly mm9_dfly (base chosen by the
# user 2026-12-10): drop MM9's mouth channel -> tiers (scales, belly, eyes, wing membrane) -> head + tail end channel
# (graded by height) -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_serpentfly_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm9/models/mm9_dfly.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$p/scripts/drop_channel.py" "$base" "$p/work/build/0_nomouth.glb" --channel 3 --material-prefix Dfly_
python3 "$xt/xeen_tiers.py" "$p/work/build/0_nomouth.glb" "$p/work/build/1_tiers.glb" "$p/spec_serpentfly.json"
python3 "$p/scripts/head_tail_region.py" "$p/work/build/1_tiers.glb" "$p/export/rob_serpentfly.glb" \
  "$p/body_serpentfly_headtail.json" --tail-full -0.35 --tail-none -0.10 --head-full 0.19 --head-none 0.15 \
  --head-y-full 0.08 --head-y-none 0.0 --preview "$p/work/build/headtail_mask.png"
python3 "$xt/preview_tiers.py" "$p/export/rob_serpentfly.glb" "$p/work/build/preview.png" \
  rob_serpentfly_a rob_serpentfly_b rob_serpentfly_c --mask
