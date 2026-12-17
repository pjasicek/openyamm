#!/usr/bin/env bash
# Extract base colour images of the five installed GLBs (read-only).
set -u
A=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audit_detail_20261211
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
M=/home/pjasicek/github/OpenYAMM/assets_source/engine/models
for n in archpriest devil horned_demon magog spider; do
  echo "=== rob_$n"
  "$PY" -I "$A/scripts/glb_images.py" "$M/rob_$n.glb" "$A/extracted" "$n"
done
