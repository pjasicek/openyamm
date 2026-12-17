#!/usr/bin/env bash
# Start a lane-L8 T family: project folders, lease, sha256 of the base (source and cooked), base summary and preview.
# usage: start_family.sh <family> <base rel to assets_source, e.g. worlds/mm7/models/mm7_m438.glb>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=$1; rel=$2
p=$repo/level_generation/creatures/rob_${fam}_claude
mkdir -p "$p/scripts" "$p/work/build" "$p/export" "$p/review"
if [ ! -f "$p/work/lease.txt" ]; then
  python3 "$repo/tools/creature_workspace.py" claim --project "$p" --identity "engine:rob_${fam}" --owner rob_L8 | tee "$p/work/lease.txt"
fi
{
  echo "source $(sha256sum "$repo/assets_source/$rel" | cut -d' ' -f1) assets_source/$rel"
  if [ -f "$repo/assets_dev/$rel" ]; then echo "cooked $(sha256sum "$repo/assets_dev/$rel" | cut -d' ' -f1) assets_dev/$rel"; fi
} | tee "$p/work/base_sha256.txt"
python3 "$repo/level_generation/creatures/rob_rat_claude/scripts/glb_summary.py" "$repo/assets_source/$rel" > "$p/work/base_summary.txt"
python3 "$repo/level_generation/creatures/xeen_tiers_claude/preview_tiers.py" "$repo/assets_source/$rel" "$p/work/base_preview.png" --mask
