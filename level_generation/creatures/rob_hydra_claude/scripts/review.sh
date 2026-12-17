#!/usr/bin/env bash
# Lane L8 gates and review for one rob_* family: winding, clips, coverage, viewer (heavyslot), check_viewer, shots,
# tiers_vs_maestro.  usage: review.sh <family> <base glb> <letters> <walk clip> <token> [<coverage skin>]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
rob=$repo/level_generation/creatures/rise_of_baa/scripts
fam=$1; base=$2; letters=$3; walk=$4; token=$5; cov=${6:-rob_${fam}_a}
p=$repo/level_generation/creatures/rob_${fam}_claude
glb=$p/export/rob_${fam}.glb
python3 $repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$glb" | tail -1
python3 $rob/clips_unchanged.py "$base" "$glb"; echo "clips_unchanged exit $?"
python3 $rob/front_coverage.py "$glb" "$cov" "$p/work/coverage_${cov}.png"
$rob/heavyslot.sh ${VIEWER_CAP:-8} python3 $rob/rob_review_viewer.py "$fam" | tail -2
node $repo/level_generation/creatures/claude_shared/check_viewer.mjs \
  "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/index.html" 120 > "$p/work/check_viewer.json" 2>&1
echo "check_viewer exit $?"; grep -E '"switched"|"failed"|consoleErrors' "$p/work/check_viewer.json"
CREATURE_3D_TOKEN=$token bash $rob/family_shots.sh "$fam" "$letters" standing_front:Standing:0:front:body \
  standing_quarter:Standing:0:quarter:body standing_right:Standing:0:right:body walk_quarter:$walk:0.5:quarter:body \
  attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body die_quarter:Death:1.0:quarter:body \
  head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head | grep -c WROTE
python3 $rob/tiers_vs_maestro.py "$fam" 0=standing_front 1=standing_quarter 2=standing_right | tail -1
