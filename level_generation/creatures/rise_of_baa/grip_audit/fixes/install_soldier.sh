#!/usr/bin/env bash
# Grip fixes: install the soldier's left-hand support fix (grip lane, coordinator 2026-12-11; lease engine:rob_soldier
# taken over from L6). The candidate becomes rob_soldier_claude/export/rob_soldier_v3.glb and export/rob_soldier.glb
# (the v2 export kept as work/grip/rob_soldier_export_before_grip.glb), then as L6's install_v2.sh: winding check,
# tools/install_model.py --engine; the all-worlds actor-model validation (retried when the shared binary crashes before
# its summary); the review viewer (scripts/viewer_rob.py, spear / glaive / glaive) and check_viewer; the composite row
# (scripts/write_rows.py, publish_row.py soldier) and check_composite. Waits for the given pid (another install) first.
# Usage: install_soldier.sh <candidate glb> [pid to wait for]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_soldier_claude
cand=$1
if [ -n "${2:-}" ]; then
    while kill -0 "$2" 2> /dev/null; do sleep 10; done
fi
mkdir -p "$p/work/grip"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$cand"
cp -n "$p/export/rob_soldier.glb" "$p/work/grip/rob_soldier_export_before_grip.glb"
cp "$cand" "$p/export/rob_soldier_v3.glb"
cp "$cand" "$p/export/rob_soldier.glb.tmp"
mv "$p/export/rob_soldier.glb.tmp" "$p/export/rob_soldier.glb"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_soldier.glb" --engine
log=$p/work/grip/validate_actor_models.log
for try in 1 2 3 4 5 6; do
    "$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$log" || true
    if grep -q "^Actor models" "$log"; then
        break
    fi
    echo "validation try $try crashed: $(head -1 "$log")"
    sleep 300
done
tail -3 "$log"
grep -q ", 0 refused" "$log"
echo "== viewer"
cd "$p"
"$s/heavyslot.sh" 8 python3 scripts/viewer_rob.py "$repo/assets_source/engine/models/rob_soldier.glb" \
    a=export/rob_soldier_spear.glb b=export/rob_soldier_glaive.glb c=export/rob_soldier_glaive.glb | tail -2
set +e
node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_soldier_claude/review/viewer/" \
    > "$p/work/grip/check_viewer_installed.json" 2>&1
echo "viewer exit $? $(grep -E '"switched"|"failed"' "$p/work/grip/check_viewer_installed.json" | tr -d '\n ')"
python3 scripts/write_rows.py
python3 "$s/publish_row.py" soldier
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/work/grip/check_composite.json" 2>&1
echo "composite exit $?"
sha256sum "$cand" "$p/export/rob_soldier_v3.glb" "$p/export/rob_soldier.glb" \
    "$repo/assets_source/engine/models/rob_soldier.glb"
