#!/usr/bin/env bash
# xeen_bar1.glb (T3 barbarians A-C; Yog's xbar_yog from remake_b kept) from the installed Xeen copy.
set -e
cd "$(dirname "$0")"
T=..; S=../../../../assets_source/worlds/xeen/models/xeen_bar1.glb; O=../../../../output/xr-rebind-c/bar
mkdir -p $O export
python3 $T/xeen_tiers.py $S $O/b1.glb spec_bar_t3.json
python3 $T/add_region.py $O/b1.glb $O/b2.glb body_bar_hair.json
python3 $T/add_region.py $O/b2.glb export/xeen_bar1.glb body_bar_skin.json
