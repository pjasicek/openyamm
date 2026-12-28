#!/usr/bin/env bash
# bake_all.sh: flat colours, normals in shards, occlusion, renders of the paint sets
set -e; T=$(dirname "$(realpath "$0")")
for s in Body Head Club; do python3 -B $T/matcol.py $s; done
N=3 TH=5 bash $T/steps.sh "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3" "bake.py Head 0/2 | bake.py Head 1/2 | bake.py Club 0/1" "bake.py Body ao | bake.py Head ao | bake.py Club ao"
python3 -B $T/bake_join.py Body 3; python3 -B $T/bake_join.py Head 2; python3 -B $T/bake_join.py Club 1
for s in Body Head Club; do python3 -B $T/clean_normal.py $s; done
N=16 TH=10 bash $T/steps.sh "repaint_views.py"
