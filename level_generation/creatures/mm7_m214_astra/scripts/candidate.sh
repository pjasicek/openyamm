#!/bin/bash
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$P/scripts
W=$P/work
A=$P/review/stop_a
B=$P/review/stop_b
F=$P/ready
export TMPDIR=$W/tmp PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONUNBUFFERED=1
py() { "$C/claude_shared/gltf_venv/bin/python" -B "$S/$@"; }
bl() { /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$S/$@"; }
python=$C/claude_shared/gltf_venv/bin/python
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" local 8 bash "$S/candidate.sh" "$@";fi
sha256sum --check "$F/sha256.txt"
dest=$W/cand
models=worlds/mm7/models
mkdir -p "$dest/source/$models" "$dest/cooked/$models"
cp --remove-destination "$F/mm7_m214.glb" "$dest/source/$models/"
sha256sum "$dest/source/$models/mm7_m214.glb" > "$B/cooked_from.txt"
python3 -B "$S/cook_models.py" --profile desktop --source "$dest/source" --output "$dest/cooked" --only "$models/mm7_m214.glb" > "$B/cook.txt"
cp --remove-destination "$W/actors.yml" "$dest/cooked/$models/"
bash "$S/private_game.sh"
