#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m406_rework_codex
g=$p/review/gates
s=level_generation/creatures/claude_shared
b=$p/export/mm7_m406.glb
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$p/scripts/bindings.py" > "$g/bindings.log"
python3 "$s/texture_quality.py" "$b" --by-bone --json "$g/texture.json" --heatmap "$g/atlas" > "$g/texture.log"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$b" > "$g/winding.log"
python3 "$s/motion_audit.py" "$b" --out "$g" > "$g/motion.log"
python3 "$p/scripts/arm_hand_gate.py" "$b" "$g/hands.json" --side 'L= L ' --side 'R= R ' --outer-only --exact > "$g/hands.log"
