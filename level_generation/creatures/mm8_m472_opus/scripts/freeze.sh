#!/usr/bin/env bash
# freeze.sh: how the mesh, clips and UVs were frozen (work/frozen/), then the bakes. Only for a new mesh: move the old work/frozen/ away first; new UVs mean new painted projections and maps.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; S=$P/scripts; mkdir -p $P/work/frozen
bash $S/any.sh bash $S/steps.sh "high.py"
for f in rig.npz clips.npz game.blend high.blend low.npz skin_cage.npz; do cp $P/work/$f $P/work/frozen/$f; done; date > $P/work/frozen/when.txt; sleep 15
GB=10 bash $S/any.sh env LIMIT=2400 N=12 W=900 bash $S/steps.sh "uv.py Body | uv.py Head"
cp $P/work/geo_Body.npz $P/work/geo_Head.npz $P/work/frozen/; sleep 15
bash $S/bakes.sh
