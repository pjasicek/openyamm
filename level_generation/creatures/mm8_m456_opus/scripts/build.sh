#!/bin/bash
# All parts from the start: body, face mesh, armour, limbs, rig. No Blender.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus/scripts; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
set -e
for f in ${1:-body head headlow torso helmet beard limbs props rig}; do echo "== $f"; $PY $S/$f.py ${2:-}; done
