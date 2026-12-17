#!/usr/bin/env bash
# rob_griffin gates: winding, clips unchanged, review viewer, check_viewer.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=griffin
p=$repo/level_generation/creatures/rob_${fam}_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m258.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/rob_${fam}.glb"; echo "winding exit $?"
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/clips_unchanged.py" "$base" "$p/export/rob_${fam}.glb"; echo "clips exit $?"
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/front_coverage.py" "$p/export/rob_${fam}.glb" rob_${fam}_a "$p/work/coverage_a.png"
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/rob_review_viewer.py" "$fam"; echo "viewer exit $?"
node "$repo/level_generation/creatures/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/index.html" 120 > "$p/work/check_viewer.json"; echo "check_viewer exit $?"
tail -c 600 "$p/work/check_viewer.json"
