#!/usr/bin/env bash
# final_run.sh <run>: work/lod0.glb -> levels, candidate, checks, every game sequence from the private copy
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus
bash $P/scripts/lods.sh; grep "^LOD\|DONE" $P/work/logs/lods.log | cut -c1-20; bash $P/scripts/candidate.sh | grep -v oytex; bash $P/scripts/check_final.sh; bash $P/scripts/game_b.sh $1 near look lod1 lod2 lod3 attack death fight corpse face back; echo RUNDONE
