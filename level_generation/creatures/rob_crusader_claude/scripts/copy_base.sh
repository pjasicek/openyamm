#!/usr/bin/env bash
# Copy the installed mm6_kni base (= mm6_kni_animfix_claude/export, sha256 1aeaa401...) and its paint sources
# (mm6_kni_codex: masters, Meshy paint) into rob_crusader_claude. Run once under the mm6:kni lease. Never writes into
# a base project.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cr=$repo/level_generation/creatures
p=$cr/rob_crusader_claude
old=$cr/mm6_kni_codex
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base/references_hd" "$p/base/meshy_body"
cp -p "$repo/assets_source/worlds/mm6/models/mm6_kni.glb" "$p/work/before/mm6_kni.glb"
cp -p "$repo/assets_source/worlds/mm6/models/mm6_kni_sword.glb" "$p/work/before/mm6_kni_sword.glb"
cp -p "$cr/mm6_kni_animfix_claude/export/mm6_kni.glb" "$p/base/mm6_kni.glb"
cp -p "$repo/assets_source/worlds/mm6/models/mm6_kni_sword.glb" "$p/base/mm6_kni_sword.glb"
cp -p "$p/base/mm6_kni.glb" "$p/work/before_texpass/mm6_kni.glb"
cp -p "$old"/references_hd/0*.png "$p/base/references_hd/"
cp -p "$old"/meshy/retexture_v1/texture_urls_0_base_color.png "$p/base/meshy_body/"
sha256sum "$p/work/before/mm6_kni.glb" "$p/base/mm6_kni.glb" "$p/base/mm6_kni_sword.glb" > "$p/base/SHA256SUMS"
cat "$p/base/SHA256SUMS"
