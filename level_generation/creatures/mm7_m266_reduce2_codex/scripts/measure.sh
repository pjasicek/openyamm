#!/usr/bin/env bash
# Run from repository root under one 8 GB heavy slot.
set -euo pipefail
p=level_generation/creatures/mm7_m266_reduce2_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$p/work/tmp"
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c 'import json; print(json.load(open("output/creature_3d_locks/mm7_m266.json"))["token"])')
python3 "$p/scripts/contract.py"
wrapper_log=$(tools/run_creature_blender.sh "$p/scripts/deviation.py")
cp "${wrapper_log#Blender log: }" "$p/review/gates/deviation.log"
audit=level_generation/creatures/audit_mm678_20261111/lod_audit
for label in before r20; do
    model=$p/work/r20.glb
    if [[ $label == before ]]; then model=$p/work/before_rework/mm7_m266.glb; fi
    python3 "$audit/shadow_check.py" 255.9 "$model" > "$p/review/gates/shadow_$label.json"
done
