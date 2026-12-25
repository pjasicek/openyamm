#!/usr/bin/env bash
# refresh.sh: clips and the turned copies again -> work/frozen/ (the mesh and the UVs stay as frozen; stops if the mesh differs)
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; F=$N/work/frozen
cmp $N/work/rig.npz $F/rig.npz || { echo "the mesh is not the frozen one"; exit 1; }
cp $N/work/{rig_cover,clips}.npz $F/ && sha256sum $F/rig.npz $F/rig_cover.npz $F/clips.npz | tee $F/sums.txt
