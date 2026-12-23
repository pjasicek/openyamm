#!/usr/bin/env bash
# All donors of the audition -> work/don_*.npz
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_lizardman_peasant_opus; V=$P/../claude_shared/gltf_venv/bin/python; L=$R/anim_library/rigs; mkdir -p $P/work
$V $P/scripts/donor.py $R/assets_source/worlds/mm8/models/mm8_lizardman_peasant.glb $P/work/don_old.npz &
for k in LIZARDWARRIOR TROGLODYTE GOBLIN WIGHT TROLL PRIEST; do $V $P/scripts/donor.py $L/lomm/$k.glb $P/work/don_$k.npz & done
$V $P/scripts/donor.py $L/mm9/LIZARDORC.glb $P/work/don_LIZARDORC.npz & wait
