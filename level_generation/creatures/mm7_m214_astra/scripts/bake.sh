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
if [[ -z "${LANE_E:-}" ]];then exec bash "$C/opus_wave/lane_e.sh" server 16 bash "$S/bake.sh" "$@";fi
sha256sum "$W/geo_Body.npz" "$W/geo_Head.npz" "$W/rig.npz" "$W/detailed.npz" > "$B/bind.txt"
if [[ ! -e $W/ao.npy || $W/detailed.npz -nt $W/ao.npy ]];then "$C/lod_repair_claude/venv/bin/python" -B "$S/ao.py" > "$B/ao.txt";fi
py paint.py "$@" > "$B/paint.txt"
py clay.py "$W/base.glb" base > "$B/base.txt"
export ASTRA_FINAL=1 ASTRA_PREVIEW="$W/base.glb"
py tiers.py > "$B/preview.txt"
