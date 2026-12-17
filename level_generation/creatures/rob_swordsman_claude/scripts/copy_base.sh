#!/usr/bin/env bash
# Copy the installed mm7_m406 base (the 2026-12-02 rework export, sha256 664a1624...) and its paint sources into
# rob_swordsman_claude. Run once under the mm7:m406 lease. Never writes into a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_swordsman_claude
old=$cr/mm7_m406_claude
mkdir -p "$p/work/before" "$p/base/texturing" "$p/base/references_hd" "$p/base/references_head" \
    "$p/base/meshy_body" "$p/base/meshy_head"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m406.glb" "$p/work/before/mm7_m406.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m406_sword.glb" "$p/work/before/mm7_m406_sword.glb"
cp -p "$cr/mm7_m406_rework_codex/export/mm7_m406.glb" "$p/base/mm7_m406.glb"
cp -p "$cr/mm7_m406_rework_codex/export/mm7_m406_sword.glb" "$p/base/mm7_m406_sword.glb"
cp -p "$old"/texturing/*.glb "$p/base/texturing/"
cp -p "$old"/references_hd/0*.png "$old/references_hd/longsword.png" "$p/base/references_hd/"
cp -p "$old"/references_head/0*.png "$p/base/references_head/"
cp -p "$old"/meshy/body_texture_v1/texture_urls_0_base_color.png "$p/base/meshy_body/"
cp -p "$old"/meshy/head_texture_v1/texture_urls_0_base_color.png "$p/base/meshy_head/"
sha256sum "$p/work/before/mm7_m406.glb" "$p/base/mm7_m406.glb" "$p/base/mm7_m406_sword.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
