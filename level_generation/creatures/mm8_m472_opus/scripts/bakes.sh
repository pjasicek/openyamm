#!/usr/bin/env bash
# bakes.sh: normals and AO on the frozen UVs, flat colours, then the renders that are painted over (work/repaint)
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; mkdir -p $P/work/repaint
bash $P/../opus_wave/heavy3.sh 16 env N=5 W=500 TH=4 LIMIT=1700 bash $D/steps.sh "bake.py Body 0/2 | bake.py Body 1/2" "bake.py Body ao | bake.py Head" "sh:$V $D/clean_join.py" "repaint_views.py"
