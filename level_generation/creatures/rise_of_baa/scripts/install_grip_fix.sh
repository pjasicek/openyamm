#!/usr/bin/env bash
# Grip fixes (grip lane, coordinator 2026-12-11): install one family's grip-fixed body as the Titan was installed.
# The candidate becomes <project>/export/rob_<family>.glb (the old export kept once as
# work/grip/rob_<family>_export_before_grip.glb), tools/install_model.py --engine, the engine's actor-model validation
# (all worlds, 0 refused), the review viewer and its composite row rebuilt (rob_review_viewer.py), check_viewer on the
# viewer and check_composite on rise_of_baa/viewer. Stops at the first failure.
# The validation runs the shared build/game/openyamm, which other sessions rebuild: a run that crashes before its
# summary line (no "Actor models" line) is retried up to 6 times, 5 minutes apart; refused models stop the install.
# SKIP_INSTALL=1 skips the export copy and install_model (resume after a crashed validation).
# Usage: [SKIP_INSTALL=1] install_grip_fix.sh <family> <candidate glb> [<other export glb to install> ...]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
fam=$1; cand=$2; shift 2
p=$c/rob_${fam}_claude
mkdir -p "$p/work/grip"
if [ -z "${SKIP_INSTALL:-}" ]; then
    cp -n "$p/export/rob_${fam}.glb" "$p/work/grip/rob_${fam}_export_before_grip.glb"
    cp "$cand" "$p/export/rob_${fam}.glb.tmp"
    mv "$p/export/rob_${fam}.glb.tmp" "$p/export/rob_${fam}.glb"
    "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$p/export/rob_${fam}.glb" --engine
    for extra in "$@"; do "$s/heavyslot.sh" 8 python3 "$repo/tools/install_model.py" "$extra" --engine; done
fi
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
"$s/heavyslot.sh" 8 python3 "$s/rob_review_viewer.py" "$fam"
set +e
node "$c/claude_shared/check_viewer.mjs" \
    "http://127.0.0.1:8912/level_generation/creatures/rob_${fam}_claude/review/viewer/index.html" 180 \
    > "$p/work/grip/check_viewer_installed.json" 2>&1
echo "viewer exit $? $(grep -E '"switched"|"failed"' "$p/work/grip/check_viewer_installed.json" | tr -d '\n ')"
node "$s/check_composite.mjs" http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/index.html 60 \
    > "$p/work/grip/check_composite.json" 2>&1
echo "composite exit $?"
sha256sum "$cand" "$p/export/rob_${fam}.glb" "$repo/assets_source/engine/models/rob_${fam}.glb"
