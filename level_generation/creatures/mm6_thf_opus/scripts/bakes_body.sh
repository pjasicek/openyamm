#!/usr/bin/env bash
# bakes_body.sh "<set> ...": after a change of the detailed model only (swap_high.py): normals and material numbers of the body, flat colours, the named paint renders. AO comes from the low mesh and stays.
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
bash $P/../opus_wave/heavy3.sh 16 env N=5 W=500 TH=4 LIMIT=1700 bash $D/steps.sh "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3" "sh:$V $D/bake_join.py Body 3; mv -f $P/work/Body_normal.png $P/work/Body_normal_new.png; mv -f $P/work/Body_normal_new.png $P/work/Body_normal_raw.png; $V $D/clean_normal.py Body; $V $D/matcol.py Body" "repaint_views.py $1"
