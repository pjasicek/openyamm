#!/usr/bin/env bash
# texture_quality gate on the Meshy uploads (placeholder material added first). Usage: bash scripts/uv_gate.sh <tag>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
mkdir -p "$here/review/uv"
for k in body head; do
  python3 "$C/uv_research_20261111/scripts/layout/glb_add_material.py" "$here/texturing/${k}_upload_$1.glb" "$here/work/${k}_gate_$1.glb"
done
python3 "$C/claude_shared/texture_quality.py" "$here/work/body_gate_$1.glb" "$here/work/head_gate_$1.glb" \
  --json "$here/work/uv_gate_$1.json" --heatmap "$here/review/uv/uv_gate_$1"
