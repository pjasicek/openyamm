#!/usr/bin/env bash
# until_views.sh: from the finished UVs to the renders for the painter: join, bake, materials, views
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; S=$P/scripts/paint; cd $P; set -e
python3 $S/join_uv.py
bash $S/run.sh 12 "bake.py Skin" "bake.py Gear" "bake.py Head" "bake.py Club"
python3 $S/matcol.py
bash $S/run.sh 12 "repaint_views.py face helmet horns breast belly back" "repaint_views.py hips arms hands legs feet vest" "repaint_views.py spikes belt buckle skirt rag inside" "repaint_views.py shins biceps wraps plates clubhead clubgrip"
echo DONE
