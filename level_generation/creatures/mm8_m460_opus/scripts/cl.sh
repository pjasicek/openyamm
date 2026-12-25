#!/usr/bin/env bash
export PYTHONDONTWRITEBYTECODE=1
# cl.sh [clips]: weights (the frozen rig, if there is one), then clips with cloth; prints a short log
P=$(dirname "$(dirname "$(realpath "$0")")"); PY=$P/../claude_shared/gltf_venv/bin/python; if [ -e $P/work/frozen/rig.npz ]; then cp $P/work/frozen/rig.npz $P/work/rig.npz; else $PY $P/scripts/rig_mesh.py | tail -1; fi; timeout 1500 $PY $P/scripts/clips.py "$@" > $P/work/logs/clips.log 2>&1; grep -v "^stand" $P/work/logs/clips.log | cut -c 1-${W:-200}
