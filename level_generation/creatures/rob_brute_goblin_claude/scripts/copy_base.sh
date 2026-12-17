#!/usr/bin/env bash
# Copy the installed mm7_m246 base (= mm7_m246_lodrepair_claude/export, sha256 1b905907...) and its paint sources
# (masters mm7_m246_claude, texpass layout uploads mm7_m246_texpass_claude) into rob_brute_goblin_claude. Run once
# under the mm7:m246 lease. Never writes into a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_brute_goblin_claude
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base/references_hd" "$p/base/texturing"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m246.glb" "$p/work/before/mm7_m246.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m246_sword.glb" "$p/work/before/mm7_m246_sword.glb"
cp -p "$cr/mm7_m246_lodrepair_claude/export/mm7_m246.glb" "$p/base/mm7_m246.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m246_sword.glb" "$p/base/mm7_m246_sword.glb"
cp -p "$p/base/mm7_m246.glb" "$p/work/before_texpass/mm7_m246.glb"
cp -p "$cr"/mm7_m246_claude/references_hd/0*.png "$p/base/references_hd/"
cp -p "$cr"/mm7_m246_texpass_claude/texturing/*.glb "$p/base/texturing/"
sha256sum "$p/work/before/mm7_m246.glb" "$p/base/mm7_m246.glb" "$p/base/mm7_m246_sword.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
