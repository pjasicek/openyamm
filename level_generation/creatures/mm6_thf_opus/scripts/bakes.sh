#!/usr/bin/env bash
# bakes.sh: normals, material numbers and AO on the frozen UVs, then the flat colours and the renders that are painted over (work/repaint)
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
bash $P/../opus_wave/heavy3.sh 16 env N=5 W=500 TH=3 LIMIT=1700 bash $D/steps.sh "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3" "bake.py Body ao | bake.py Head" "sh:$V $D/bake_join.py Body 3; $V $D/clean_normal.py Body; $V $D/clean_normal.py Head; $V $D/matcol.py Body; $V $D/matcol.py Head" \
 "repaint_views.py face hair handl handr bits dagl dagr | repaint_views.py cloak hood jerkin shirt | repaint_views.py trousers bootl bootr gear"
