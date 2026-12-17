#!/usr/bin/env bash
# Grip check: install the Plague Zombie with the closed fist (work/grip/fist_v13.glb) and the pickaxe with the haft
# thinned at the grip (work/grip/pickaxe_thin70.glb) (coordinator 2026-12-11 "install"), as L8 installed them:
# tier_c/export/rob_plague_zombie.glb and rob_plague_zombie_pickaxe.glb through tools/install_model.py --engine, the
# engine's actor-model validation, the review viewer rebuilt from the engine copy, check_viewer on it and
# check_composite on rise_of_baa/viewer. The old exports stay in work/grip/. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_zombie_claude
e=$p/tier_c/export
w=$p/work/grip
for f in rob_plague_zombie rob_plague_zombie_pickaxe; do
  [ -e "$w/${f}_export_before_grip.glb" ] || cp "$e/$f.glb" "$w/${f}_export_before_grip.glb"
done
cp "$w/fist_v13.glb" "$e/rob_plague_zombie.glb.tmp"
mv "$e/rob_plague_zombie.glb.tmp" "$e/rob_plague_zombie.glb"
cp "$w/pickaxe_thin70.glb" "$e/rob_plague_zombie_pickaxe.glb.tmp"
mv "$e/rob_plague_zombie_pickaxe.glb.tmp" "$e/rob_plague_zombie_pickaxe.glb"
"$s/heavyslot.sh" 8 bash "$s/install_plague_zombie.sh"
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$w/validate_actor_models.log"
tail -3 "$w/validate_actor_models.log"
grep -q ", 0 refused" "$w/validate_actor_models.log"
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" zombie
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_zombie_claude/review/viewer/index.html" 180 \
    > "$w/check_viewer_installed.json" 2>&1
echo "viewer exit $? $(grep -E '"switched"|"failed"' "$w/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$w/check_composite.json" 2>&1
echo "composite exit $?"
