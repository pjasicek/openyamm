#!/usr/bin/env bash
# build.sh: grey model from the sculpts. Order matters: skin and robe first, hidden faces after every change of clip or mesh.
set -eu; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/claude
python3 -B $C/skin.py; python3 -B $C/drape.py; python3 -B $C/hidden.py | tail -2; python3 -B $C/mesh.py; python3 -B $C/clipset.py | tail -1; python3 -B $C/write.py
