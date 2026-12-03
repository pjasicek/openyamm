#!/usr/bin/env bash
# Keep each serial group under its matching memory cap.
set -euo pipefail
p="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$p/../../.." && pwd)"
cd "$p"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work/tmp"
slot="$repo/output/xeen_model_remake/heavyslot.sh"
shared="$repo/level_generation/creatures/claude_shared"
metrics="$p/review/metrics"
glb="$p/export/mm7_m398.glb"

case "${1:-}" in
  asset-audits)
    python3 "$shared/motion_audit.py" "$glb" --out "$metrics" > "$metrics/motion.log"
    python3 "$shared/texture_quality.py" "$glb" --json "$metrics/atlas.json" > "$metrics/atlas.txt"
    python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$glb" \
      "$p"/export/mm7_m398_{sword,arrows,arrows_flank}.glb > "$metrics/winding.txt"
    python3 scripts/check.py audit
    python3 scripts/lod_review.py
    python3 scripts/check.py stage > "$metrics/cook.txt"
    python3 -u "$repo/level_generation/creatures/mm9_skeletonwarrior_claude/scripts/arm_hand_gate.py" "$glb" \
      "$metrics/arm-hand.json" --side 'L= L ' --side 'R= R ' --outer-only --exact > "$metrics/arm-hand.txt"
    python3 scripts/check.py config
    ;;
  staged-game)
    engine=("$repo/build/game/openyamm" --asset-root "$p/work/stage" --user-data "$p/work/user-data")
    "${engine[@]}" --world mm7 --headless-validate-actor-models > "$metrics/engine-binding.txt" 2>&1
    OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding \
      "${engine[@]}" --world mm6 --headless-run-regression-suite actors > "$metrics/engine-regression.txt" 2>&1
    ;;
  '')
    "$slot" 4 "$p/scripts/check.sh" asset-audits
    "$slot" 6 "$p/scripts/check.sh" staged-game
    status=0
    "$p/scripts/gates.sh" || status=$?
    python3 scripts/check.py summary
    exit "$status"
    ;;
  *) exit 2 ;;
esac
