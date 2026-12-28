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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 4 bash "$S/package.sh" "$@";fi
sha256sum --check "$B/bind.txt"
py farmaps.py > "$B/farmaps.txt"
py clay.py "$F/mm7_m214.glb" final > "$B/export.txt"
py rows.py > "$B/rows.txt"
py wax_probe.py > "$B/wax.txt"
py texture_quality.py "$F/mm7_m214.glb" --by-bone --json "$B/quality.json" > "$B/quality.txt"
sha256sum "$F/mm7_m214.glb" "$F/actors_rows.patch" > "$F/sha256.txt"
