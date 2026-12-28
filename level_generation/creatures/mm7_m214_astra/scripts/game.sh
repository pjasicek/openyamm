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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" local 6 bash "$S/game.sh" "$@";fi
test -s "$W/cand/cooked/worlds/mm7/models/mm7_m214.glb"
if [[ $# == 0 ]];then
    for run in new portraits shot fall profile over motion lod1 lod2 lod3 guard rear;do
        py ingame.py "$run"
    done
    py ingame.py speed 1 670 .53 5 .05
    py bindings.py > "$B/bindings.txt"
else
    py ingame.py "$@"
fi
