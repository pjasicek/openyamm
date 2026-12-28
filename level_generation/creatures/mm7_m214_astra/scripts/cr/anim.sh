#!/bin/bash
# only the clips again, on the mesh of the last build.py
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
cp $P/work/cr/rig_base.npz $P/work/rig.npz; cp $P/work/cr/clips_base.npz $P/work/cr/clips.npz
for s in attack others carry tall clear; do $PY $P/scripts/cr/$s.py; done
