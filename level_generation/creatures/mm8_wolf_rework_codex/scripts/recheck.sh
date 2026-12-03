#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export TMPDIR="$p/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 OPENYAMM_START_MINIMIZED=1
cd "$repo"
case "$1" in
  build)
    python3 "$p/scripts/motion.py"
    bash "$p/scripts/audit.sh" after
    python3 "$p/scripts/stage.py" after > "$p/review/after/stage.log"
    python3 "$p/scripts/viewer.py"
    python3 "$p/scripts/contracts.py"
    python3 "$p/scripts/proof.py" after
    ;;
  runtime)
    cd "$p/work/runs/after"
    root="$p/work/roots/after"; game="$repo/build/game/openyamm"
    for world in mm8 xeen; do
      "$game" --asset-root "$root" --world "$world" --headless-validate-actor-models > "$p/review/after/validate-$world.log" 2>&1
    done
    ;;
  regression)
    cd "$p/work/runs/after"
    for filter in mm6_mm7_mm8_actor_models_build_every_binding mm8_wolf_actor_models_keep_native_sizes_and_roles; do
      world=mm8
      if [[ $filter == mm6_* ]]; then world=mm6; fi
      OPENYAMM_REGRESSION_FILTER="$filter" "$repo/build/game/openyamm" --asset-root "$p/work/roots/after" --world "$world" --headless-run-regression-suite actors > "$p/review/after/$filter.log" 2>&1
      rg -F "[PASS] $filter" "$p/review/after/$filter.log"
    done
    ;;
  photos)
    for world in mm8 xeen; do python3 "$p/scripts/game.py" after "$world"; done
    ;;
  xeen-photos)
    for side in before after; do python3 "$p/scripts/game.py" "$side" xeen; done
    ;;
  viewer)
    bash "$p/scripts/browser.sh" "$p/../claude_shared/check_viewer.mjs" 'http://127.0.0.1:8912/level_generation/creatures/mm8_wolf_rework_codex/review/viewer/?t=0.596&role=attack_melee&view=side#mm8_wolf' 120 > "$p/review/viewer-check.json"
    bash "$p/scripts/browser.sh" "$p/scripts/shots.mjs" > "$p/work/shots.log"
    ;;
  attachments)
    python3 "$p/../claude_shared/detached_parts_audit.py" "$p/export/mm8_wolf.glb" --json "$p/review/after/attachment.json" > "$p/review/after/attachment.txt"
    python3 "$p/../audit_mm678_20261111/lod_audit/shadow_check.py" 320.4766210711113 "$p/export/mm8_wolf.glb" > "$p/review/after/shadow.json"
    python3 tools/xeen/build_world.py --check > "$p/review/after/xeen-check.txt" 2>&1
    ;;
  shadows-before|shadows-after)
    for q in 1 3; do python3 "$p/scripts/game.py" "${1#shadows-}" mm8 "$q"; done
    ;;
esac
