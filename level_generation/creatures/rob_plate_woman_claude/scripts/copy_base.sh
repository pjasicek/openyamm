#!/usr/bin/env bash
# Copy the installed mm7_m230 base (assets_source, sha256 add4d66a...; no project export matches it: LOD repair and gait
# passes were installed after mm7_m230_claude's export) and its masters (mm7_m230_claude) into rob_plate_woman_claude.
# Run once under the mm7:m230 lease. Never writes into a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_plate_woman_claude
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base/references_hd"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m230.glb" "$p/work/before/mm7_m230.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m230_sword.glb" "$p/work/before/mm7_m230_sword.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m230.glb" "$p/base/mm7_m230.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m230_sword.glb" "$p/base/mm7_m230_sword.glb"
cp -p "$p/base/mm7_m230.glb" "$p/work/before_texpass/mm7_m230.glb"
cp -p "$cr"/mm7_m230_claude/references_hd/0*.png "$p/base/references_hd/"
sha256sum "$p/work/before/mm7_m230.glb" "$p/base/mm7_m230.glb" "$p/base/mm7_m230_sword.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
