#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
proj="$PWD";repo=$(cd ../../.. && pwd);slot="$repo/output/xeen_model_remake/heavyslot.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
if [[ ! -d work/runtime_root ]]; then "$slot" 4 cp -al "$repo/assets_dev" work/runtime_root; fi
"$slot" 4 bash -ec 'scripts/cook.sh; python3 scripts/stage.py'
"$slot" 4 bash -ec '
 scripts/gates.sh
 python3 scripts/contracts.py >review/gates/contracts.log
 python3 scripts/surface.py --all >review/gates/surface.log
 python3 scripts/paint_proof.py
 python3 ../claude_shared/texture_quality.py work/before_rework/mm7_m342.glb export/mm7_m342.glb --json review/gates/texture.json >review/gates/texture.log
' >work/verify-physical.log 2>&1 & phys=$!
"$slot" 6 bash -ec 'scripts/game-shots.sh after; scripts/game-validation.sh; scripts/wander-shots.sh; scripts/lod_views.sh; scripts/rollback_lod_control.sh' >work/verify-game.log 2>&1 & game=$!
"$slot" 4 bash -ec '
 export TMPDIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
 python3 "$1/tools/run_creature_review.py" --project "$PWD" check >review/gates/viewer.log 2>&1
 node scripts/shots.mjs
 node scripts/shots.mjs --raw
 scripts/media.sh
 python3 scripts/phase_strips.py
' browser "$repo" >work/verify-viewer.log 2>&1 & browser=$!
failed=0
for id in "$phys" "$game" "$browser"; do wait "$id" || failed=1; done
[[ $failed == 0 ]]
"$slot" 4 bash -ec 'python3 scripts/make_sheets.py; python3 scripts/native_crops.py; python3 scripts/receipt.py'
