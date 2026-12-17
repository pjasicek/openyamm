#!/usr/bin/env bash
# Copy the installed mm6_gua base (= lod_repair_claude export) and its texture sources into rob_soldier_claude.
# Run once under the mm6:gua lease. Never writes into the base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
base=$repo/level_generation/creatures/mm6_gua_rebuild_claude
p=$repo/level_generation/creatures/rob_soldier_claude
mkdir -p "$p/work/before" "$p/base/texturing" "$p/base/textures" "$p/base/references_hd" "$p/base/references_head" \
    "$p/base/meshy_body" "$p/base/meshy_head" "$p/base/requests"
cp -p "$repo/assets_source/worlds/mm6/models/mm6_gua.glb" "$p/work/before/mm6_gua.glb"
cp -p "$repo/assets_source/worlds/mm6/models/mm6_gua_halberd.glb" "$p/work/before/mm6_gua_halberd.glb"
cp -p "$repo/level_generation/creatures/lod_repair_claude/export/mm6_gua.glb" "$p/base/mm6_gua.glb"
cp -p "$base/export/mm6_gua_halberd.glb" "$p/base/mm6_gua_halberd.glb"
cp -p "$base/texturing/gua_body_upload.glb" "$base/texturing/gua_head_upload.glb" "$p/base/texturing/"
cp -p "$base"/textures/* "$p/base/textures/"
cp -p "$base"/references_hd/0*.png "$p/base/references_hd/"
cp -p "$base"/references_head/0*.png "$p/base/references_head/"
cp -p "$base"/meshy/retexture_body_v1/texture_urls_0_base_color.png "$p/base/meshy_body/"
cp -p "$base"/meshy/retexture_head_v1/texture_urls_0_base_color.png "$p/base/meshy_head/"
cp -p "$base"/requests/*.json "$p/base/requests/"
sha256sum "$p/work/before/mm6_gua.glb" "$p/base/mm6_gua.glb" "$p/base/mm6_gua_halberd.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
