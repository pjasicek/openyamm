#!/usr/bin/env bash
# Lane L8 batch 3: previews of alternative bases for the families whose silhouette differs from Maestro's
# (spider: mm7_m402, xeen_spi1; serpentfly: mm7_m186, mm9_dfly). Read only.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
xt=$repo/level_generation/creatures/xeen_tiers_claude
c=$repo/level_generation/creatures
python3 "$xt/preview_tiers.py" "$repo/assets_source/worlds/mm7/models/mm7_m402.glb" "$c/rob_spider_claude/work/alt_mm7_m402_preview.png"
python3 "$xt/preview_tiers.py" "$repo/assets_source/worlds/xeen/models/xeen_spi1.glb" "$c/rob_spider_claude/work/alt_xeen_spi1_preview.png"
python3 "$xt/preview_tiers.py" "$repo/assets_source/worlds/mm7/models/mm7_m186.glb" "$c/rob_serpentfly_claude/work/alt_mm7_m186_preview.png"
python3 "$xt/preview_tiers.py" "$repo/assets_source/worlds/mm9/models/mm9_dfly.glb" "$c/rob_serpentfly_claude/work/alt_mm9_dfly_preview.png"
