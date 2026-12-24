#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md) in a shared Codex slot
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; s=$1; I=(); Y=$P/references_repaint/style; V=""; X=()
case $s in
    trunk) V="front left right back"; X=($Y/trunk_front.png $Y/trunk_back.png);; sleeve) V="front outer back inner"; X=($Y/sleeve.png);; leg) V="front outer back inner"; X=($Y/boot.png);;
    toe) V="top"; X=($P/references_repaint/leg_front.png);; hand) V="back palm thumb little"; X=($Y/hand.png);; face) V="front left right"; X=($Y/face_front.png $Y/face_three.png);; cloth) X=($Y/cape.png $Y/trunk_back.png);;
esac
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done; for x in "${X[@]}"; do I+=(-i "$x"); done
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm7_m294_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order $V, then the style pictures. Produce one painted image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository. ${2:-}" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
