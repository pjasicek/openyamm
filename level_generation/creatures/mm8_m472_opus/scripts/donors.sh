#!/bin/bash
# Samples the donor rigs into work/donor_*.npz; which rigs they are stands in work/donor_clips.json ("rigs"), never in git.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; PY=$P/../claude_shared/gltf_venv/bin/python
for k in CASTER WALKER; do $PY $P/scripts/donor.py "$($PY -c "import json,sys; print(json.load(open('$P/work/donor_clips.json'))['rigs']['$k'])")" donor_$k.npz; done
