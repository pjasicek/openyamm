#!/bin/bash
# everything after a change of mesh, rig or clips: round.sh, then the head at the full look limits
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus
bash $P/scripts/round.sh "$@" | grep -v clear; $P/../claude_shared/gltf_venv/bin/python $P/scripts/look_gate.py | tee $P/work/logs/look_gate.log | grep -E "LOOK|rest point"; $P/../claude_shared/gltf_venv/bin/python $P/scripts/chin_gate.py | tee $P/work/logs/chin_gate.log
