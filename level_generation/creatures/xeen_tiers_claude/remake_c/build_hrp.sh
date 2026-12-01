#!/usr/bin/env bash
# xeen_hrp.glb (R11 Bat Queen, T3 harpies) from the installed MM6 harpy; scratch in output/xr-rebind-c/hrp.
set -e
cd "$(dirname "$0")"
T=..; S=../../../../assets_source/worlds/mm6/models/mm6_hrp.glb; O=../../../../output/xr-rebind-c/hrp
mkdir -p $O export
python3 $T/xeen_tiers.py $S $O/h1.glb spec_xeen_hrp.json
python3 $T/add_region.py $O/h1.glb $O/h2.glb body_hrp_dress.json
python3 $T/add_region.py $O/h2.glb $O/h3.glb body_hrp_legs.json
python3 $T/add_region.py $O/h3.glb $O/h4.glb body_hrp_skin.json
python3 material_skin.py $O/h4.glb export/xeen_hrp.glb skin_hrp_textures.json
