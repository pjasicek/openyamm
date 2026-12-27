#!/usr/bin/env bash
# bake_front.sh: garments' detailed mesh again, its bake into the finished Body normals, then the flat colours and the renders of the set `front`
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
GB=12 N=5 W=260 bash $D/any.sh env N=5 W=260 bash $D/steps.sh "garments.py" "sh:cp $P/work/high_garments.npz $P/work/frozen/high_garments.npz" "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3" "sh:$V $D/bake_join.py Body 3; cp $P/work/Body_normal.png $P/work/Body_normal_raw.png; $V $D/clean_normal.py Body; $V $D/matcol.py Body" "repaint_views.py front"
