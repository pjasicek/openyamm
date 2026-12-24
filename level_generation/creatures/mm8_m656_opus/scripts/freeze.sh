#!/usr/bin/env bash
# freeze.sh: the accepted mesh, clips and detailed parts -> work/frozen/ (once; UVs, bakes, paint and LODs read only from there)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; F=$P/work/frozen
[[ -e $F/rig.npz ]] && { echo "already frozen"; exit 1; }
mkdir -p $F/parts $F/props; cp $P/work/rig.npz $P/work/clips.npz $F/ && cp $P/work/parts/*.npz $F/parts/ && cp $P/work/props/parts/Sword.npz $P/work/props/parts/Scabbard.npz $F/props/ && cp $P/work/high/Skin.npz $F/skin_cut.npz; (cd $F && sha256sum rig.npz clips.npz) | tee $F/sums.txt
