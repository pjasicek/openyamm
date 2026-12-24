#!/bin/bash
# All parts from the start: body, face mesh, clothes, armour, hair, limbs. No Blender. About 2 minutes.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus/scripts; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
set -e
for f in ${1:-body head headlow tunic armour hair limbs props rig}; do echo "== $f"; $PY $S/$f.py ${2:-}; done
