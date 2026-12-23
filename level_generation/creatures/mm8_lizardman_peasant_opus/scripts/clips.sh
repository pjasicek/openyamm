#!/usr/bin/env bash
# clips.sh <clips for the gate>: clips, film, gate, hole test, path, clay GLB
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); PY=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=6
$PY $P/scripts/clips.py | grep -vE '^(Run|Sprint|Walk): ' ; $PY $P/scripts/clay_glb.py | tail -1; bash $P/scripts/strips.sh "$@"; $PY $P/scripts/traj.py
