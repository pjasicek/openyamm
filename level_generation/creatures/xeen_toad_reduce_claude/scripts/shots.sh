#!/usr/bin/env bash
# Textured review renders (render_pair.py) of one toad GLB in every skin. Usage: scripts/shots.sh <glb> <prefix>
cd "$(dirname "$0")/.."
S="front=Standing@0.5:0,-1,0.35:3.4:auto:50;;q34=Standing@0.5:0.8,-0.8,0.45:3.6:auto:50;;back=Standing@0.5:-0.3,1,0.5:3.6:auto:50"
S="$S;;side=Standing@0.5:1,0,0.15:3.6:auto:50;;walk=Walking@0.3:0.8,-0.8,0.4:3.6:auto:50;;run=Running@0.35:0.9,-0.5,0.3:3.8:auto:50"
S="$S;;attack=Attack@0.42:0.9,-0.6,0.3:3.8:auto:50;;dead=Dead@0.5:0.6,-0.7,0.9:3.6:auto:50"
S="$S;;face=Standing@0.5:0.35,-1,0.3:1.25:0,-0.72,0.62:50;;mouth=Attack@0.42:1,-0.25,0.15:1.3:0,-0.7,0.58:50"
S="$S;;forefoot=Standing@0.5:0.7,-1,0.6:1.1:0.38,-0.5,0.12:50;;hindfoot=Standing@0.5:1,-0.2,0.5:1.2:0.6,0.2,0.15:50"
/home/pjasicek/github/OpenYAMM/output/xeen_model_remake/heavyslot.sh 8 /snap/bin/blender --background --factory-startup --threads 4 \
  -P scripts/render_pair.py -- "$1" Toad "$2" toad_a,toad_b,toad_c,xstk_b,xstk_c "$S" 2>&1 | grep -E "Error|Trace" || true
echo SHOTSDONE
