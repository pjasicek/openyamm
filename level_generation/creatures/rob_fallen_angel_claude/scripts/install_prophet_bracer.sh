#!/usr/bin/env bash
# Install rob_prophet bracer v6 (orchestrator 2026-12-12: "install rob_prophet v6"): the old export kept as
# work/forearm_fix/before_fix/rob_prophet.glb, the candidate copied to export/, tools/install_model.py --engine, actor
# validation (0 refused), review viewer rebuilt from the engine copy, check_viewer and check_composite, the Android
# cook of this model under the install lock, and the Android receipt's textures listed before and after (to find this
# model's stale cooked textures). Stops at the first failure. --after-install resumes after install_model.py
# (then --no-validate skips the actor validation).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
p=$c/rob_prophet_claude
w=$p/work/forearm_fix
o=$w/install
lock=$repo/assets_source/.cook-cache/install.lock
export HEAVYSLOT_PRIO=1
mkdir -p "$o" "$w/before_fix"
if [[ "${1:-}" != --after-install ]]; then
[[ -f "$w/before_fix/rob_prophet.glb" ]] || cp "$p/export/rob_prophet.glb" "$w/before_fix/rob_prophet.glb"
cp "$w/rob_prophet_bracer_v6.glb" "$p/export/rob_prophet.glb.tmp"
mv "$p/export/rob_prophet.glb.tmp" "$p/export/rob_prophet.glb"
"$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_prophet.glb" --engine > "$o/install.log" 2>&1
tail -3 "$o/install.log"
fi
if [[ "${2:-}" != --no-validate ]]; then
"$s/heavyslot.sh" 6 bash "$s/validate_actor_models.sh" "$o/validate.log"
tail -1 "$o/validate.log"
grep -q ", 0 refused" "$o/validate.log"
fi
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" prophet
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_prophet_claude/review/viewer/index.html" 180 \
    > "$o/check_viewer.json" 2>&1 && v=0 || v=$?
echo "viewer exit $v $(grep -E '"switched"|"failed"' "$o/check_viewer.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$o/check_composite.json" 2>&1 && k=0 || k=$?
echo "composite exit $k"
"$s/heavyslot.sh" 8 flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile android \
    --only engine/models/rob_prophet.glb > "$o/cook_android.log" 2>&1
tail -1 "$o/cook_android.log"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify.log" 2>&1 && x=0 || x=$?
echo "verify exit $x"; grep -c "^unreferenced" "$o/cook_verify.log" || true
grep "^unreferenced" "$o/cook_verify.log" || true
sha256sum "$p/export/rob_prophet.glb" "$repo/assets_source/engine/models/rob_prophet.glb"
