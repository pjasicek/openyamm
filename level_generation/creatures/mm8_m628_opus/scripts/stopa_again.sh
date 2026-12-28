#!/usr/bin/env bash
# stopa_again.sh: breeches, rig, all clips, then stopa_all.sh
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python
bash $P/scripts/py.sh cloth.py legs | tail -1; $V $P/scripts/rig.py | head -1; bash $P/scripts/solve_all.sh > $P/work/tmp/solve_all.txt 2>&1; grep -E "contacts|mm at frame|left in|short" $P/work/tmp/solve_all.txt | cut -c1-150; $V $P/scripts/flight.py | tail -1
bash $P/scripts/stopa_all.sh
