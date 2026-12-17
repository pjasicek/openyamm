#!/usr/bin/env bash
# Copy the installed mm7_m461 base (= mm7_m461_animfix_claude/export, sha256 dec13f0a...; its texture pass came from
# mm8_m480_texpass_claude) and its paint sources (masters mm8_m480_claude, texpass Meshy paints and AO) into
# rob_troll_claude. Run once under the mm7:m461 lease. Never writes into a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_troll_claude
m480=$cr/mm8_m480_claude
tp=$cr/mm8_m480_texpass_claude
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base/references_hd" "$p/base/meshy_body" "$p/base/meshy_head" \
    "$p/base/textures" "$p/base/texturing" "$p/base/requests"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m461.glb" "$p/work/before/mm7_m461.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m461_club.glb" "$p/work/before/mm7_m461_club.glb"
cp -p "$cr/mm7_m461_animfix_claude/export/mm7_m461.glb" "$p/base/mm7_m461.glb"
cp -p "$repo/assets_source/worlds/mm7/models/mm7_m461_club.glb" "$p/base/mm7_m461_club.glb"
cp -p "$p/base/mm7_m461.glb" "$p/work/before_texpass/mm7_m461.glb"
cp -p "$m480"/references_hd/0[0-4]_*.png "$m480"/references_hd/head_*.png "$m480"/references_hd/club.png \
    "$p/base/references_hd/"
rm -f "$p/base/references_hd/00_three_quarter_v1.png" "$p/base/references_hd/03_left_v1.png"
cp -p "$tp"/meshy/body_retexture_v2/texture_urls_0_base_color.png "$p/base/meshy_body/"
cp -p "$tp"/meshy/head_retexture_v2/texture_urls_0_base_color.png "$p/base/meshy_head/"
cp -p "$tp"/textures/* "$p/base/textures/"
cp -p "$tp"/texturing/uv_fine_*.glb "$p/base/texturing/"
cp -p "$tp"/requests/*.json "$p/base/requests/"
sha256sum "$p/work/before/mm7_m461.glb" "$p/base/mm7_m461.glb" "$p/base/mm7_m461_club.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
