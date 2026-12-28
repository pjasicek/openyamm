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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 16 bash "$S/rebuild.sh" "$@";fi
test -s "$W/geo_Head.npz"
test -s "$W/geo_Body.npz"
py head_c.py > "$B/shape.txt"
py clay.py > "$W/tmp/clay.txt"
py contour.py > $B/contour.txt
bl touch.py -- Attack Death Dead > "$W/tmp/contact.txt"
if grep -E '^(trim-|turn|upper|q-upper)' "$W/tmp/contact.txt";then exit 1;fi
echo detail
py detail.py bake > "$B/detail.txt"
echo layout
bash "$S/freeze.sh" > "$W/tmp/layout_check.txt"
bash "$S/project.sh"
echo baking
bash "$S/bake.sh" "$@"
bash "$S/distance.sh"
