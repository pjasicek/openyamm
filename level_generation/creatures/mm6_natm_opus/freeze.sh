#!/usr/bin/env bash
# freeze.sh: the accepted mesh, clips and detailed parts -> work/frozen/ (once; UVs, bakes, paint and LODs read only from there)
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; F=$N/work/frozen
[[ -e $F/rig.npz ]] && { echo "already frozen"; exit 1; }
cp $N/work/{rig,rig_cover,clips,gear_hi,skin,spear,buckler,spear_hi,buckler_hi}.npz $F/ && sha256sum $F/rig.npz $F/rig_cover.npz $F/clips.npz | tee $F/sums.txt
