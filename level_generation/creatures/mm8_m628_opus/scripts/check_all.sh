#!/usr/bin/env bash
# check_all.sh: rig, all clips, GLB, limb table, every gate, holes -> work/tmp/check_all.txt and review/stopA/gates/
P=$(dirname "$(dirname "$(realpath "$0")")"); V=$P/../claude_shared/gltf_venv/bin/python; O=$P/work/tmp/check_all.txt
{ $V $P/scripts/rig.py | head -1 | cut -c1-300; bash $P/scripts/solve_all.sh; $V $P/scripts/model_table.py; bash $P/scripts/gates_final.sh 2.34; bash $P/scripts/holes.sh; } > $O 2>&1
