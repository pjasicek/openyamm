#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
after=export/mm7_m342.glb
g=review/gates
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$after" >"$g/winding.log"
python3 ../claude_shared/motion_audit.py "$after" --out "$g/after" >"$g/motion.log"
for r in before after; do
 python3 ../audit_mm678_20261111/fixes/rebuild_measure.py "$g/$r/mm7_m342.json" biped standing=Standing walking=Walk2 run=Jog attack_melee=Walking attack_ranged=Walking cast=Standing hit=Hit fidget=Fidget dying=Death >"$g/${r}_metrics.json"
done
python3 scripts/arm_contacts.py "$after" "$g/arms.json" --side 'L= L ' --side 'R= R ' --outer-only --exact --fps 120 >"$g/arms.log"
python3 scripts/robe_substeps.py "$after" "$g/robe.json" >"$g/robe.log"
python3 ../claude_shared/new_clip_measure.py "$after" Walk2,Walking,Jog,Standing,Fidget,Hit,Death,Dead --fps 60 --json "$g/floor.json" >"$g/floor.log"
