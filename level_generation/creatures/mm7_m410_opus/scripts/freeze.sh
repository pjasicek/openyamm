#!/usr/bin/env bash
# freeze.sh: the accepted mesh, rig, clips, dagger and detailed figure -> work/frozen/ (once; UVs, bakes, paint and LODs read only from there). The clips may still be renewed: work/clips.npz is read by the export.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; F=$P/work/frozen
[[ -e $F/rig.npz ]] && { echo "already frozen"; exit 1; }
mkdir -p $F; cp $P/work/rig.npz $P/work/dagger.npz $P/work/high.blend $F/ && (cd $F && sha256sum rig.npz dagger.npz high.blend) | tee $F/sums.txt
