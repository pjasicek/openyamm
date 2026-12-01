#!/usr/bin/env bash
# remake_a (2026-12-01): rebuild the six Xeen copies into export/ from their sources. Install each with
#   python3 tools/install_model.py level_generation/creatures/xeen_tiers_claude/remake_a/export/<name>.glb --world xeen
# after check_winding.py. Scratch goes to output/xr-rebind-a/build (hard-linkable, delete when done).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
cd $repo
T=level_generation/creatures/xeen_tiers_claude
R=$T/remake_a
W=output/xr-rebind-a/build
mkdir -p $W $R/export

# R2 great birds A/B: MM7 roc + tiers, then head (channel 2) and neck ruff (channel 3) carved out of body region 0
python3 $T/xeen_tiers.py assets_source/worlds/mm7/models/mm7_m390.glb $W/m390_t.glb $R/spec_rocs.json
python3 $T/add_region.py $W/m390_t.glb $W/m390_h.glb $R/body_rocs_head.json
python3 $T/add_region.py $W/m390_h.glb $R/export/xeen_m390.glb $R/body_rocs_ruff.json

# R1 griffin: MM7 griffin + golden tier
python3 $T/xeen_tiers.py assets_source/worlds/mm7/models/mm7_m258.glb $R/export/xeen_m258.glb $R/spec_griffin.json

# R3 tomb ghosts: MM7 hooded ghost + tiers, then the bones (channel 1)
python3 $T/xeen_tiers.py assets_source/worlds/mm7/models/mm7_m242.glb $W/m242_t.glb $R/spec_tomb_ghosts.json
python3 $T/add_region.py $W/m242_t.glb $R/export/xeen_m242.glb $R/body_tomb_ghosts_bones.json

# R4 floating skulls: the guardian project's export + two skins, the Power Lich's own emission colours
python3 $T/xeen_tiers.py level_generation/creatures/xeen_guardian_claude/export/xeen_guardian.glb $W/guardian_t.glb \
    $R/spec_skulls.json
python3 $R/recolor_emission.py $W/guardian_t.glb $R/export/xeen_guardian.glb xgdn_lich --red 255,140,100 \
    --green 170,70,255

# R5 Ice Troll: the session-5 Snow Beast copy (xeen_tiers_claude/export/xeen_bf.glb) + xbf_b
python3 $T/xeen_tiers.py $T/export/xeen_bf.glb $R/export/xeen_bf.glb $R/spec_ice_troll.json

# R6 Iguanasaurus: MM9 basilisk + three green tiers
python3 $T/xeen_tiers.py assets_source/worlds/mm9/models/mm9_basilisk.glb $R/export/xeen_basilisk.glb \
    $R/spec_iguanasaurus.json

python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $R/export/*.glb
