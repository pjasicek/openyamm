#!/usr/bin/env bash
export PYTHONDONTWRITEBYTECODE=1
# bakes.sh: normals, material numbers and AO on the frozen UVs, then the flat colours and the renders that are painted over (work/repaint). With work/tmp/TRIAL present everything goes to work/tmp/trial.
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
bash $P/../opus_wave/heavy3.sh 12 env N=5 W=500 TH=3 LIMIT=1700 bash $D/steps.sh "bake.py Body 0/2 | bake.py Body 1/2" "bake.py Body ao | bake.py Head" "sh:$V $D/bake_join.py Body 2; $V $D/clean_normal.py Body; $V $D/clean_normal.py Head; $V $D/matcol.py Body; $V $D/matcol.py Head" \
 "repaint_views.py face hair chest top collar front | repaint_views.py skirt belt cuffl cuffr handl handr footl footr"
