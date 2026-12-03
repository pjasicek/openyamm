#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
scripts/06_motion.sh
python3 ../audit_mm678_20261111/fixes/attack_tools/ratio.py work/06_floor.glb Walking > work/08_walk.log
python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m352.glb --candidate work/06_floor.glb --set walking=Walking --set run=Jog >work/08_gait.log 2>&1 || true
