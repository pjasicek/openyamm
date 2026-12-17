#!/usr/bin/env bash
# Mesh chain up to the retexture upload: clean_wi -> fit_wi -> rig_wi -> graft_hands -> uv_wi (frozen once uploaded).
# Usage: TOKEN=<lease> scripts/chain_mesh.sh <tag>   (Blender jobs through heavyslot.sh)
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_witch_claude
HS=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
EB=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm9_ebora_claude/source/ebora/ebora.glb
t=$1
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
$P/scripts/B.sh clean_wi.py $P/work/asm_v1.npz $EB $P/work/clean_v1.blend $P/work/clean_v1.json
bash $P/scripts/fit_round.sh v1 | grep -E "FIT|DUMP" | cut -c1-300
$P/scripts/B.sh rig_wi.py $P/work/fit_v1.blend $P/work/rig_v1.blend $P/work/rig_v1.json | cut -c1-300
$P/scripts/B.sh graft_hands.py $P/scripts/graft_wi.json | grep GRAFT | cut -c1-300
$HS 16 $P/scripts/B.sh uv_wi.py $P/work/hands_v1.blend $P/work/uv_$t.blend $P/texturing/wi_body_upload.glb \
  $P/texturing/wi_head_upload.glb $P/work/uv_$t.json $P/scripts/fit_wi.json | grep -E "^UV|FACES" | cut -c1-400
