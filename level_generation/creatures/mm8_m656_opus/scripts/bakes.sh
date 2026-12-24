#!/usr/bin/env bash
# bakes.sh: normals, material numbers and AO of the body on the frozen UVs, then the flat colours and the renders that are painted over (work/repaint). Head, sword and scabbard: steps.sh "bake.py Head | bake.py Sword | bake.py Scabbard"
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
bash $P/../opus_wave/heavy3.sh 16 env N=4 W=260 TH=5 LIMIT=1700 bash $D/steps.sh "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3 | bake.py Body ao" "sh:$V $D/bake_join.py Body 3; $V $D/clean_normal.py Body; $V $D/matcol.py Body" \
 "repaint_views.py helmet horns belt | repaint_views.py tunic pauld boots | repaint_views.py arms hands trousers"
