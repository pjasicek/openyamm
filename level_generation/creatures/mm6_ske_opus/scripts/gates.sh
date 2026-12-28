#!/usr/bin/env bash
# gates.sh: every shared motion check on the real body's clips -> work/gates.txt; run export.py (or export_paint.py) first
P="$(cd "$(dirname "$0")/.." && pwd)"; W="$P/../opus_wave"; export OPENBLAS_NUM_THREADS=1; G="$P/work/tools/export/ske.glb"; R="$P/work/gates.txt"
{
echo "== gait_gate"; python3 "$P/../claude_shared/gait_gate.py" "$G"
echo "== toe_drag"; python3 "$W/motion_trace/toe_drag.py" "$G" $(python3 "$P/scripts/strides.py")
echo "== flips over 60 degrees"; "$P/../claude_shared/gltf_venv/bin/python" "$W/leadg_flips.py" "$G" 60
echo "== loops (mm)"; "$P/../claude_shared/gltf_venv/bin/python" "$W/leadg_loops.py" "$G"
echo "== feet"; for k in "Attack Hit Fidget" "Death Dead Standing" Walking Running Sprint; do python3 "$P/scripts/feet.py" $k & done; wait
echo "== scan"; python3 "$W/motion_trace/scan.py" "$G"
echo "== energy (attack)"; python3 "$W/attack_review/energy.py" mm6_ske_opus/work/tools ske.glb sword.glb R 0.60 Attack Sword
} > "$R" 2>&1
cut -c1-230 "$R"
