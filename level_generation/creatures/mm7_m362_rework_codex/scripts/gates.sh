#!/usr/bin/env bash
set -eu
g=review/gates
m=export/mm7_m362.glb
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$m" >"$g/winding.log"
python3 scripts/proof.py
python3 scripts/dense.py >"$g/dense.log"
python3 ../claude_shared/texture_quality.py work/before_rework/mm7_m362.glb "$m" --json "$g/texture.json" >"$g/texture.log"
python3 ../audit_mm678_20261111/lod_audit/shadow_check.py 91.3 "$m" >"$g/shadow.json"
python3 ../claude_shared/motion_audit.py "$m" --out "$g/after" >work/motion_after.log
python3 ../audit_mm678_20261111/fixes/rebuild_measure.py "$g/after/mm7_m362.json" biped standing=Standing walking=Walking attack_melee=Walking attack_ranged=Walking cast=Standing hit=Hit fidget=Fidget run=Jog dying=Death >"$g/after/metrics.json"
python3 scripts/timing.py
python3 scripts/temporal.py
scripts/appearance.sh
