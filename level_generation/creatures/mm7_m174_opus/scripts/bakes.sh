#!/usr/bin/env bash
# bakes.sh: normals, material numbers and AO of both sets on the frozen UVs (Body in three shards)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; D=$P/scripts; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
GB=16 N=5 W=260 bash $D/any.sh env N=5 W=260 bash $D/steps.sh "bake.py Body 0/3 | bake.py Body 1/3 | bake.py Body 2/3 | bake.py Body ao | bake.py Head" "sh:$V $D/bake_join.py Body 3; $V $D/clean_normal.py Body; $V $D/clean_normal.py Head"
