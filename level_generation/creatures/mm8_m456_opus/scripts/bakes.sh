#!/usr/bin/env bash
# bakes.sh: high.blend, normals, material numbers and AO of all sets on the frozen UVs, then the flat colours and the renders that are painted over ($WORKDIR/repaint). After freeze.py and uv.py.
P=$(dirname "$(dirname "$(realpath "$0")")"); D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
bash $P/../opus_wave/heavy3.sh 16 env N=4 W=260 TH=5 LIMIT=1700 bash $D/steps.sh "high.py" "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3 | bake.py Body ao" "bake.py Head | bake.py Sword" \
 "sh:$V $D/bake_join.py Body 3; for s in Body Head; do $V $D/clean_normal.py \$s; done; for s in Body Head Sword; do $V $D/matcol.py \$s; done" \
 "repaint_views.py face helmet crest | repaint_views.py plate waist sleeves | repaint_views.py arms hands | repaint_views.py legs knees boots"
