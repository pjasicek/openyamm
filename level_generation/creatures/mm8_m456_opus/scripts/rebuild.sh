#!/usr/bin/env bash
# rebuild.sh: work/rig.npz + work/clips.npz (reshape.py, clips.py) -> work/frozen -> export/mm8_m456_opus.glb with the maps composed anew from the merged paint (work/repaint) and tune.json. UVs, bake and paint stay.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; S=$P/scripts; export TMPDIR=$P/work/tmp; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; set -eo pipefail
$PY $S/reshape.py freeze; bash $S/paint.sh compose | tail -3      # the maps are always made from tune.json: work/maps may hold an older paint
bash $P/../opus_wave/heavy3.sh 8 $PY $S/lods.py 2>&1 | tail -12
