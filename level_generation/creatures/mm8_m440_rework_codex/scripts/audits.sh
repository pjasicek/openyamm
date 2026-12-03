#!/usr/bin/env bash
# Run in one heavyslot.sh 4 scope.
set -eu
p=level_generation/creatures/mm8_m440_rework_codex
s=level_generation/creatures/claude_shared
g="$p/review/metrics"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$s/reduction_uv_audit.py" "$p/export/mm8_m440.glb" "$p/work/before_rework/mm8_m440.glb" --json "$g/uv.json" > "$g/uv.log"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$p/export/mm8_m440.glb" > "$g/winding.log"
python3 level_generation/creatures/mm7_m406_rework_codex/scripts/arm_hand_gate.py "$p/export/mm8_m440.glb" "$g/hands.json" --side L=_L_ --side R=_R_ --outer-only --exact > "$g/hands.log"
python3 "$p/scripts/measure.py" > "$g/physical.log"
