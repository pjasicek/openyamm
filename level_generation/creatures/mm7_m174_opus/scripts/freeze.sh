#!/usr/bin/env bash
# freeze.sh: the accepted mesh, clips and detailed parts -> work/frozen/ (once, after the lead's word; UVs, bakes, paint and LODs read only from there)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; F=$P/work/frozen
[[ -e $F/rig.npz ]] && { echo "already frozen"; exit 1; }
mkdir -p $F && cp $P/work/rig.npz $P/work/clips.npz $P/work/high_arms.npz $P/work/high_garments.npz $P/work/high_headgear.npz $P/work/high_mantle.npz $F/ && sha256sum $F/rig.npz $F/clips.npz | tee $F/sums.txt
