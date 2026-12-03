#!/usr/bin/env bash
# Run this script inside one heavyslot.sh 6 scope. All game runs are sequential.
set -eu
project="$PWD/level_generation/creatures/mm8_m440_rework_codex"
repo=$PWD
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [[ -f "$project/work/baked-far" ]]; then python3 "$project/scripts/shadow_contacts.py"; fi
python3 "$project/scripts/viewer.py"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/mm8_m440.glb" > "$project/review/metrics/winding.log"
kit="$project/../lod_repair_claude/scripts"
mkdir -p "$project/work/lod-check"
ln -sf "$project/work/before_rework/mm8_m440.glb" "$project/work/lod-check/before.glb"
ln -sf "$project/export/mm8_m440.glb" "$project/work/lod-check/candidate.glb"
python3 "$kit/lod_split.py" "$project/work/lod-check" "$project/work/lod-check/before.glb" "$project/work/lod-check/candidate.glb"
bash "$project/scripts/gates.sh" --lod-in-slot
python3 "$kit/lod_score.py" "$project/work/lod-check" > "$project/review/metrics/lod-switch.tsv"
python3 "$project/scripts/stage.py"
bash "$project/scripts/gates.sh" --in-slot || echo "Shared gate findings in review/gates"

mkdir -p "$project/work/headless"
(cd "$project/work/headless"
  b="$repo/build/game/openyamm"
  root="$project/work/stage/roots/candidate"
  "$b" --asset-root "$root" --world mm8 --headless-validate-actor-models > "$project/review/metrics/validator.log" 2>&1
  OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$b" --asset-root "$root" --world mm6 --headless-run-regression-suite actors > "$project/review/metrics/regression.log" 2>&1
)
for side in before candidate; do
  for place in out in; do
    python3 "$project/scripts/game.py" "$side" "$place" || echo "Game receipt missing: $side $place"
  done
done

python3 level_generation/creatures/claude_shared/motion_audit.py "$project/export/mm8_m440.glb" --out "$project/review/metrics"
python3 level_generation/creatures/claude_shared/texture_quality.py "$project/export/mm8_m440.glb" --by-bone --json "$project/review/metrics/texture.json" > "$project/review/metrics/texture.log"
bash "$project/scripts/audits.sh" || echo "See physical audit log"
python3 "$project/scripts/contracts.py"
bash "$project/scripts/browser.sh"
python3 "$project/scripts/sheets.py"
python3 "$project/scripts/receipt.py"
