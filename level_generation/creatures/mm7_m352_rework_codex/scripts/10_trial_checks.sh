#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
p=work/10_clear.glb
python3 ../audit_mm678_20261111/fixes/attack_tools/ratio.py "$p" Walking >work/10_clear_ratio.log
python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m352.glb --candidate "$p" --set walking=Walking --set run=Jog >work/10_clear_gait.log 2>&1
python3 ../mm9_peasantm1_claude/scripts/jitter_gate.py "$p" work/06_clips.glb work/10_clear_jitter.json --side 'L= L ' --side 'R= R ' >work/10_clear_jitter.log
python3 ../mm9_peasantm1_claude/scripts/arm_hand_gate.py "$p" work/10_clear_arm.json --side 'L= L ' --side 'R= R ' --outer-only --exact > work/10_clear_arm.log
