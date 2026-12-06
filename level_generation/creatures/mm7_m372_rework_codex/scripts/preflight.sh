#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$PWD/work/tmp"
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py export/mm7_m372.glb >review/gates/winding.log
if [[ ${1:-} != --verify-cook ]]; then scripts/cook.sh; fi
python3 scripts/paint_proof.py
python3 ../claude_shared/motion_audit.py work/before_rework/mm7_m372.glb --out review/gates/before >review/gates/before-motion.log
python3 ../claude_shared/motion_audit.py export/mm7_m372.glb --out review/gates/after >review/gates/after-motion.log
for r in before after; do
 python3 ../audit_mm678_20261111/fixes/rebuild_measure.py review/gates/$r/mm7_m372.json biped standing=Standing walking=Walk2 run=Jog attack_melee=Walking attack_ranged=Walking cast=Standing hit=Hit fidget=Fidget dying=Death >review/gates/${r}_metrics.json
done
