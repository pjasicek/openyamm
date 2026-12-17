#!/usr/bin/env bash
# One review round for rob_storm_elemental: build -> winding -> clips -> coverage -> viewer -> check_viewer -> shots -> sheet.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=storm_elemental
p=$repo/level_generation/creatures/rob_${fam}_claude
rob=$repo/level_generation/creatures/rise_of_baa/scripts
base=$repo/assets_source/worlds/mm6/models/mm6_djn.glb
bash "$p/scripts/build.sh" > "$p/work/build/build.log" 2>&1
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/rob_$fam.glb"
python3 "$rob/clips_unchanged.py" "$base" "$p/export/rob_$fam.glb"
python3 "$rob/front_coverage.py" "$p/export/rob_$fam.glb" "rob_${fam}_a" "$p/work/coverage_rob_${fam}_a.png"
python3 "$p/scripts/viewer.py" "$fam" | tail -2
node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" \
  "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/index.html" 120 > "$p/work/check_viewer.json"
echo "check_viewer exit 0"; grep -E "\"switched\"|\"failed\"" "$p/work/check_viewer.json" || true
CREATURE_3D_TOKEN=9e1b6a7532d24e35aba9d864fb443ea8 bash "$rob/family_shots.sh" "$fam" abc \
  standing_front:Standing:0:front:body standing_quarter:Standing:0:quarter:body standing_right:Standing:0:right:body \
  walk_quarter:Walking:0.5:quarter:body attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body \
  die_quarter:Death:1.0:quarter:body head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head | tail -1
python3 "$rob/tiers_vs_maestro.py" "$fam" 0=standing_front 1=standing_quarter 2=standing_right
