#!/usr/bin/env bash
# Plate woman mesh chain up to the retexture uploads (frozen once uploaded):
# clean_pw -> fit_pw -> rig_pw -> graft_hands (graft_pw.json) -> hair_label -> reduce_pw (LOD0 cut before the UVs) -> uv_pw.
# Usage: TOKEN=<lease> scripts/chain_mesh.sh <tag> [from-step]   (steps: clean fit rig graft hair reduce uv; REDUCE=<Body triangles>)
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
HS=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
EB=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm9_ebora_claude/source/ebora/ebora.glb
W=$P/work
t=$1; from=${2:-clean}
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
steps=(clean fit rig graft hair reduce uv); go=0
for s in "${steps[@]}"; do
  [ "$s" = "$from" ] && go=1
  [ $go = 1 ] || continue
  case $s in
    clean) $P/scripts/B.sh clean_pw.py $W/asm_v1.npz $W/tier_b_v1.npz $W/tier_c_v1.npz $EB $W/clean_v1.blend $W/clean_v1.json ;;
    fit) bash $P/scripts/fit_round.sh v1 | grep -E "FIT|DUMP" | cut -c1-300 ;;
    rig) $P/scripts/B.sh rig_pw.py $W/fit_v1.blend $W/rig_v1.blend $W/rig_v1.json | cut -c1-300 ;;
    graft) $P/scripts/B.sh graft_hands.py $P/scripts/graft_pw.json | grep GRAFT | cut -c1-300 ;;
    hair) $P/scripts/B.sh hair_label.py $W/hands_v1.blend $W/hair_v1.blend $P/references_hd/clean $W/hair_v1.json ;;
    reduce) $P/scripts/B.sh reduce_pw.py $W/hair_v1.blend $W/reduced_v1.blend ${REDUCE:-16000} | cut -c1-400 ;;
    uv) $HS 16 $P/scripts/B.sh uv_pw.py $W/reduced_v1.blend $W/uv_$t.blend $P/texturing $W/uv_$t.json $P/scripts/fit_pw.json \
          | grep -E "^UV|FACES" | cut -c1-500 ;;
  esac
done
