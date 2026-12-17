#!/usr/bin/env bash
# Install the Imp texture polish (coordinator's go, 2026-12-11): n/export/rob_imp.glb (built by final_round.sh p8)
# through install_model.py --engine (cook sidecar rob_imp.cook.yml beside the source), the engine's actor-model
# validation over all worlds (0 refused), the staged viewer promoted, check_viewer, the composite row published and
# check_composite. Stops at the first failure.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
n=$c/rob_imp_claude/n
L=$n/polish/install
mkdir -p "$L"
want=ad9f48517b3109d20c07a5f8f4f4a90f042bc77dc5e043bbf42dba38f0f9d991
sha256sum "$n/export/rob_imp.glb" | grep -q "^$want " || { echo "export changed since the sheet"; exit 1; }
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$n/export/rob_imp.glb" --engine 2>&1 | tail -6
sha256sum "$n/export/rob_imp.glb" "$repo/assets_source/engine/models/rob_imp.glb" "$repo/assets_dev/engine/models/rob_imp.glb" \
  | tee "$L/sha256.txt"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
  "$repo/assets_source/engine/models/rob_imp.glb" 2>&1 | tail -1
log=$L/validate_actor_models.log
for try in 1 2 3 4 5 6; do
  "$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$log" || true
  if grep -q "^Actor models" "$log"; then break; fi
  echo "validation try $try crashed: $(head -1 "$log")"
  sleep 300
done
grep "^Actor models" "$log"
grep -q ", 0 refused" "$log"
bash "$n/scripts/promote_stage.sh"
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer/" \
  > "$L/check_viewer.json" 2>&1 && echo "CHECK_VIEWER ok" || { echo "CHECK_VIEWER FAILED"; exit 1; }
cp "$n/polish/shots_p8/q.png" "$n/review/polish_stand.png"
python3 "$n/polish/scripts/imp_row.py" "$want"
python3 "$s/publish_row.py" imp
set +e
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
  > "$L/check_composite.json" 2>&1
echo "composite exit $?"
