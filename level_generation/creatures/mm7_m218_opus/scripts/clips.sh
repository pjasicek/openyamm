#!/usr/bin/env bash
# All motion steps in order (about 40 s): weights, donors, legs, arms and spear, the lunge (replaces solve.py's attack), loincloth.
set -e
V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus/scripts; export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
$V $S/rig.py; $V $S/clips.py > /dev/null; $V $S/legs.py | tail -1 | tr ',' '\n' | grep short | grep -v ': 0.0' || true; $V $S/solve.py; $V $S/lunge.py; $V $S/death.py; $V $S/cloth.py
