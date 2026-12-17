#!/usr/bin/env bash
# Copy the installed mm7_m218 base (assets_source; sha256 in base/SHA256SUMS) and its masters (mm7_m218_claude) into rob_druid_claude.
# Run once under the base's lease. Never writes into a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_druid_claude
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base/references_hd"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m218.glb" "$p/work/before/mm7_m218.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m218_spear.glb" "$p/work/before/mm7_m218_spear.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m218.glb" "$p/base/mm7_m218.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m218_spear.glb" "$p/base/mm7_m218_spear.glb"
cp -p "$p/base/mm7_m218.glb" "$p/work/before_texpass/mm7_m218.glb"
cp -p "$cr"/mm7_m218_claude/references_hd/0*.png "$p/base/references_hd/"
sha256sum "$p/work/before/mm7_m218.glb" "$p/base/mm7_m218.glb" "$p/base/mm7_m218_spear.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
