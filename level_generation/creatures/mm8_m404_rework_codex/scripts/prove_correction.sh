#!/usr/bin/env bash
# Execute from the repository root with the original project lease in the environment.
set -euo pipefail
p=level_generation/creatures/mm8_m404_rework_codex
slot=output/xeen_model_remake/heavyslot.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "${1:-all}" in
  geometry)
    "$slot" 16 bash -ec 'p=$1
      tools/run_creature_blender.sh "$p/scripts/retreat_fit.py"' _ "$p"
    bash "$0" fitted ;;
  fitted)
    "$slot" 16 bash -ec 'p=$1
      tools/run_creature_blender.sh "$p/scripts/clear_return.py"
      python3 "$p/scripts/grip_fit1.py" near
      cp "$p/work/correction1/finished.glb" "$p/export/mm8_m404.glb"
      tools/run_creature_blender.sh "$p/scripts/gates.py" after || python3 "$p/scripts/verify_gates.py"' _ "$p"
    bash "$0" desktop
    "$slot" 16 bash -ec 'p=$1
      python3 "$p/scripts/verify_gates.py"
      tools/run_creature_blender.sh "$p/scripts/physical_proof.py"
      tools/run_creature_blender.sh "$p/scripts/intersections.py" after' _ "$p" ;;
  desktop)
    "$slot" 6 bash -ec 'p=$1
      python3 "$p/scripts/stage.py" candidate
      python3 "$p/scripts/contracts.py"
      bash "$p/scripts/regression.sh"
      for shot in "candidate out" "candidate in" "candidate out 1" "candidate out 3"; do python3 "$p/scripts/game.py" $shot; done' _ "$p" ;;
  measurements)
    "$slot" 6 bash -ec 'p=$1
      bash "$p/scripts/audit.sh" after
      python3 "$p/scripts/performance_contract.py"
      python3 "$p/scripts/stance.py"
      python3 "$p/scripts/look.py"
      python3 "$p/scripts/surface.py"
      python3 "$p/scripts/silhouettes.py"
      python3 "$p/scripts/silhouettes.py" --with-sword
      python3 "$p/scripts/dense.py"
      python3 "$p/scripts/release.py"
      python3 "$p/scripts/measurements.py"
      python3 "$p/scripts/gate_inventory.py"
      python3 "$p/scripts/witness_plates.py"' _ "$p" ;;
  media)
    "$slot" 6 bash -ec 'p=$1
      python3 "$p/scripts/viewer.py"
      bash "$p/scripts/media.sh"
      python3 "$p/scripts/sheets.py"
      python3 "$p/scripts/playback.py"
      python3 "$p/scripts/contracts.py"' _ "$p" ;;
  all)
    for check in geometry measurements media; do bash "$0" "$check"; done ;;
  *) exit 2 ;;
esac
