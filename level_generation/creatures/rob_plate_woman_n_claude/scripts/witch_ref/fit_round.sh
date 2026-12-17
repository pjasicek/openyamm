#!/usr/bin/env bash
# fit_wi.py with the config, dump, joint sheets. Usage: TOKEN=<lease> scripts/fit_round.sh <tag>
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
t=$1
$P/scripts/B.sh fit_wi.py $P/work/clean_v1.blend $P/scripts/fit_wi.json $P/work/fit_$t.blend $P/work/fit_$t.json
$P/scripts/B.sh dump_blend.py $P/work/fit_$t.blend $P/work/fit_$t.npz $P/work/fit_${t}_joints.json
$G -c "
import json; J=json.load(open('$P/work/fit_${t}_joints.json')); J={k:v for k,v in J.items() if 'Bip01' in k and 'Finger' not in k}; json.dump(J,open('$P/work/fit_${t}_pts.json','w'))"
$G $P/scripts/mark_points.py $P/work/fit_$t.npz $P/review/fit_${t}_front.png $P/work/fit_${t}_pts.json 0 -0.8,-0.85,0.8,1.1 900
$G $P/scripts/mark_points.py $P/work/fit_$t.npz $P/review/fit_${t}_back.png $P/work/fit_${t}_pts.json 180 -0.8,-0.85,0.8,1.1 600
