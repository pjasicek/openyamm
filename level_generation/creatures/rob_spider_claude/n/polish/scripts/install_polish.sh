#!/usr/bin/env bash
# Install the spider texture polish (after the coordinator's go): n/export/rob_spider.glb and rob_spider_widow.glb
# (built by final_round.sh s5) through install_model.py --engine (cook sidecars beside the sources), winding on the
# installed copies, the engine's actor-model validation over all worlds (0 refused), check_viewer on the live viewer
# (round.sh s5 built it), the composite row published and check_composite. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
n=$c/rob_spider_claude/n
wind=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
L=$n/polish/install
mkdir -p "$L"
want_a=12b797f68a4e47d57d1eb087d2e33e7f828848625c017dbbd3a41adb4d703333
want_w=902b89efec577898383b60c5d54b769ff13734eab7f33ffe87edf4ce9bcb88cb
sha256sum "$n/export/rob_spider.glb" | grep -q "^$want_a " || { echo "rob_spider export changed since the sheet"; exit 1; }
sha256sum "$n/export/rob_spider_widow.glb" | grep -q "^$want_w " || { echo "widow export changed since the sheet"; exit 1; }
for M in rob_spider rob_spider_widow; do
  "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$n/export/$M.glb" --engine 2>&1 | tail -4
  python3 "$wind" "$repo/assets_source/engine/models/$M.glb" 2>&1 | tail -1
  python3 "$wind" "$repo/assets_dev/engine/models/$M.glb" 2>&1 | tail -1
done
sha256sum "$n/export/rob_spider.glb" "$n/export/rob_spider_widow.glb" \
  "$repo/assets_source/engine/models/rob_spider.glb" "$repo/assets_source/engine/models/rob_spider_widow.glb" \
  "$repo/assets_dev/engine/models/rob_spider.glb" "$repo/assets_dev/engine/models/rob_spider_widow.glb" | tee "$L/sha256.txt"
log=$L/validate_actor_models.log
for try in 1 2 3 4 5 6; do
  "$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$log" || true
  if grep -q "^Actor models" "$log"; then break; fi
  echo "validation try $try crashed: $(head -1 "$log")"
  sleep 300
done
grep "^Actor models" "$log"
grep -q ", 0 refused" "$log"
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_spider_claude/n/review/viewer/" \
  > "$L/check_viewer.json" 2>&1 && echo "CHECK_VIEWER ok" || { echo "CHECK_VIEWER FAILED"; exit 1; }
python3 "$n/polish/scripts/spider_row.py" "$want_a" "$want_w"
python3 "$s/publish_row.py" spider
set +e
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
  > "$L/check_composite.json" 2>&1
echo "composite exit $?"
