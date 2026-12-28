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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 4 bash "$S/freeze.sh";fi
for k in Head Body; do
    if [[ ! -e "$W/geo_$k.npz" ]];then bl uv.py -- "$k" > "$B/uv_$k.txt"; fi
done
py clay.py "$W/uv.glb" uv
py texture_quality.py "$W/uv.glb" --by-bone --heatmap "$B/uv" --json "$B/uv.json" > "$B/uv.txt"
grep '^uv.glb' "$B/uv.txt"
