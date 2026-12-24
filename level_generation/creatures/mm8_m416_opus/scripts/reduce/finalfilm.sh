#!/usr/bin/env bash
# finalfilm.sh: installed (old) against the reduced body (new), gear as installed: LOD2 at its size, next to the installed neighbours LOD1 (up) and LOD3; then close up with only the shadow mesh in question
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; W=$P/work/reduce; f=$P/scripts/reduce/f.sh; V=$P/../claude_shared/gltf_venv/bin/python; M=$P/../mm7_m170_opus/scripts/reduce/measure.py
s() { echo "$1/mm8_m416.glb+$1/mm8_m416_crossbow.glb+$1/mm8_m416_bolt.glb+$1/mm8_m416_quiver.glb"; }
O=$(s $W/before/source); N=$(s $W/set)
bash $f e2 --lod 2 --tiers 3 old=$O new=$N up=$O@1; $V -B $M $W/film/e2 old new; $V -B $M $W/film/e2 up old new
bash $f e3 --lod 3 low=$O old=$O@2 new=$N@2; $V -B $M $W/film/e3 low old new
