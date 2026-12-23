#!/usr/bin/env bash
# Tip 6: the figure with her dagger at 96 and 200 pixels height, from the front and the side, enlarged without smoothing: review/silhouette.png
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; T=$P/work/tmp
for c in 114 238; do for k in Standing:1 Walk2:3 Attack:3; do f=; [ ${k%:*} = Attack ] && f=f=10,20; $S/bl.sh strip.py $T/sil_${k%:*}_$c.png ${k%:*} ${k#*:} $f rows=bf,bs cell=$c > /dev/null & done; done; wait
${P%/*}/claude_shared/gltf_venv/bin/python $S/silhouette.py
