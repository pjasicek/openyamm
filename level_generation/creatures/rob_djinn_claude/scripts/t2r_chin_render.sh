#!/usr/bin/env bash
# T2R goatee split: review renders through heavyslot and headless Blender, then the sheet
# review/chin_t2r/chin_A_vs_BC.png.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_djinn_claude
O=$P/review/chin_t2r
TOK=$(awk '{print $5}' "$P/work/before_t2r/lease_t2r.txt")
mkdir -p "$O/tiles"
python3 "$P/scripts/t2r_chin_sheet.py" prep "$P/work/source_mm6_djn.glb" "$O/split_report_meta.npz" "$O/render_faces.json"
bash "$C/rise_of_baa/scripts/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$TOK" \
    level_generation/creatures/rob_djinn_claude/scripts/t2r_chin_render.py \
    "$P/work/source_mm6_djn.glb" "$O/render_faces.json" "$O/tiles"
python3 "$P/scripts/t2r_chin_sheet.py" compose "$O/tiles" "$O/chin_A_vs_BC.png"
