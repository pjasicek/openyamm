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

if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" local 6 bash "$S/capture_c.sh";fi
bash "$S/candidate.sh"
py ingame.py portraits
py lineups.py
py skin_samples.py > "$B/skin_samples.txt"
for run in new rear lod1 lod2 lod3 shot guard motion fall profile over; do py ingame.py "$run"; done
py ingame.py speed 1 670 .53 5 .05
py game_pairs.py
py bindings.py > "$B/bindings.txt"
py cloth_samples.py > "$B/cloth_samples.txt"
