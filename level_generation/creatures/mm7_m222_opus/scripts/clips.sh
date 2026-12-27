#!/usr/bin/env bash
# All motion steps in order (about 3 min): weights, donors, legs, arms and scimitar, the attack (attack.py; what legs.py and solve.py make of it is the rejected first version and is replaced here), death, everything that hangs.
set -e
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus/scripts; V=$S/../../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
$V $S/rig.py; $V $S/clips.py > /dev/null; $V $S/legs.py | tail -1 | tr ',' '\n' | grep short | grep -v ': 0.0' || true; $V $S/solve.py; $V $S/attack.py > /dev/null; $V $S/death.py; $V $S/hang.py > /dev/null; $V $S/hang.py      # twice: the plate has to see the hair as it swings
