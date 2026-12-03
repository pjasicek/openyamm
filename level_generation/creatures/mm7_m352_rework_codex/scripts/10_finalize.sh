#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
python3 scripts/10_clearance.py
python3 ../audit_mm678_20261111/fixes/attack_tools/ratio.py work/10_clear.glb Walking >work/10_final_ratio.log
python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m352.glb --candidate work/10_clear.glb --set walking=Walking --set run=Jog >work/10_final_gait.log 2>&1 || true
python3 ../mm9_peasantm1_claude/scripts/jitter_gate.py work/10_clear.glb work/06_clips.glb work/10_final_jitter.json --side 'L= L ' --side 'R= R ' >work/10_final_jitter.log
