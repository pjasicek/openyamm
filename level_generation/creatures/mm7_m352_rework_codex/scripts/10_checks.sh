#!/usr/bin/env bash
# Run within one heavy slot. Each process exits before the next starts.
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
after=export/mm7_m352.glb
g=review/gates
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$after" >"$g/10_winding.log"
python3 ../claude_shared/texture_quality.py work/before_rework/mm7_m352.glb "$after" --json "$g/10_texture.json" >"$g/10_texture.log"
python3 ../claude_shared/motion_audit.py work/before_rework/mm7_m352.glb --out "$g/before" > "$g/10_before.log"
python3 ../claude_shared/motion_audit.py "$after" --out "$g/after" > "$g/10_after.log"
for name in before after; do
    python3 ../audit_mm678_20261111/fixes/rebuild_measure.py "$g/$name/mm7_m352.json" biped standing=Standing walking=Walking attack_melee=Walking attack_ranged=Walking cast=Standing hit=Hit fidget=Fidget run=Jog dying=Death > "$g/10_${name}_metrics.json"
done
python3 ../mm9_peasantm1_claude/scripts/arm_hand_gate.py "$after" "$g/10_arms.json" --side 'L= L ' --side 'R= R ' --outer-only --exact >"$g/10_arms.log"
python3 ../mm9_peasantm1_claude/scripts/jitter_gate.py "$after" work/06_clips.glb "$g/10_jitter.json" --side 'L= L ' --side 'R= R ' > "$g/10_jitter.log"
python3 ../claude_shared/new_clip_measure.py "$after" Standing,Walking,Jog,Hit,Fidget,Death,Dead --fps 48 --json "$g/10_floor.json" > "$g/10_floor.log"

python3 scripts/14_winding.py >review/gates/10_orientation_detail.log
python3 scripts/14_studs.py >review/gates/14_fasteners.log

python3 ../audit_mm678_20261111/lod_audit/shadow_check.py 103.739 "$after" >"$g/14_shadow.json"
