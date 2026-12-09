#!/bin/bash
# Copies the native HUD art this mockup uses into proposal_b/art (originals untouched).
set -e
SRC=/home/pjasicek/github/OpenYAMM/assets_source/engine/icons_x2
SHARED=/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/shared/art
DST=/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/art
mkdir -p "$DST"
for f in obsidian_frame_bl obsidian_frame_bottom obsidian_frame_br obsidian_frame_left obsidian_frame_right \
    obsidian_frame_tl obsidian_frame_top obsidian_frame_tr obsidian_hud_buff_expiring obsidian_hud_buff_hover \
    obsidian_hud_buff_normal obsidian_hud_buff_overflow obsidian_hud_status_plate obsidian_party_endcap_socket \
    obsidian_party_endcap_compact obsidian_personal_buffs obsidian_hud_selection_diamond obsidian_reading_surface \
    obsidian_hud_clock_plate obsidian_hud_topbar_flat; do
    cp "$SRC/$f.png" "$DST/$f.png"
done
cp "$SHARED"/obsidian_buff_sb*.png "$DST/"
cp "$SHARED"/obsidian_aggro_*.png "$DST/"
chmod 0644 "$DST"/*.png
ls "$DST" | wc -l
