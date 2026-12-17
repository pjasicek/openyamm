#!/usr/bin/env bash
# One colour round for rob_drake: build, gates, shots, tiers-vs-Maestro sheet.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_drake_claude
bash "$p/scripts/build.sh" > "$p/work/build/build.log" 2>&1
bash "$p/scripts/gates.sh" 2>&1 | grep -E "exit|IDENT|DIFF|cover|switched|failed|WINDING"
CREATURE_3D_TOKEN=3bc256bd42804ec18e531ea99f5f1d07 bash "$repo/level_generation/creatures/rise_of_baa/scripts/family_shots.sh" drake abc \
  standing_front:Fly:0:front:body standing_quarter:Fly:0:quarter:body standing_right:Fly:0:right:body \
  walk_quarter:Fly:0.5:quarter:body attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body \
  die_quarter:Death:0.7:quarter:body head_quarter:Fly:0:quarter:head head_front:Fly:0:front:head 2>&1 | grep WROTE
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/tiers_vs_maestro.py" drake 0=standing_front 1=standing_quarter 2=standing_right
