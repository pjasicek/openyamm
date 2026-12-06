#!/bin/bash
set -u
cd "$(dirname "$0")/.."
p=$PWD; repo=$(cd ../../.. && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR="$PWD/work/tmp"
dispatch() {
  local label=$1 cap=$2 cmd=$3
  (scripts/dispatch.sh "$cap" bash -ec "$cmd" >"work/$label.log" 2>&1; echo "$?" >"work/$label.exit") &
}
dispatch physical 4 'python3 scripts/receipt.py; python3 scripts/contracts.py >review/gates/contracts.log; python3 scripts/dense.py >review/gates/dense.log; ../claude_shared/partuv_venv/bin/python scripts/contacts.py revised 481 >review/gates/revised-surfaces.log; ../claude_shared/partuv_venv/bin/python scripts/contacts.py before 61 >review/gates/before-surfaces.log'
dispatch quant 4 'bash scripts/preflight.sh --verify-cook; python3 ../claude_shared/texture_quality.py work/before_rework/mm7_m372.glb export/mm7_m372.glb --json review/gates/texture.json >review/gates/texture.log; python3 ../audit_mm678_20261111/lod_audit/shadow_check.py 100.2 export/mm7_m372.glb >review/gates/revised-shadow.json; python3 ../lod_repair_claude/scripts/lod_split.py review/levels/revised export/mm7_m372.glb; python3 scripts/levels.py'
dispatch sites 6 'for t in princess town emerald after; do python3 scripts/tour.py "$t"; done; scripts/game-validation.sh; python3 scripts/trace.py; scripts/wander-shots.sh; python3 scripts/lod_views.py; python3 scripts/tour.py levels; if [[ ! -s review/game/levels_before/receipt.json ]]; then python3 scripts/tour.py levels_before; fi'
dispatch visual 4 'node scripts/shots.mjs --raw; scripts/media.sh; python3 scripts/game-rate.py; python3 scripts/phase_strips.py; node scripts/shots.mjs --jog; python3 scripts/jog-media.py >review/walk/jog_receipt.json; node scripts/shots.mjs; TMPDIR=/proc/$BASHPID/cwd/work/tmp python3 ../../../tools/run_creature_review.py --project "$PWD" check >review/gates/viewer-check.json'
wait
