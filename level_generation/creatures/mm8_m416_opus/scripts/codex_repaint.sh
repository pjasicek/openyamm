#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md) in a shared Codex slot
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; s=$1; I=(); Y=$P/references_repaint/style; H=$P/references_head; D=$P/references_hd; X=()
case $s in
    vest) V="front left back right up"; X=($Y/vest_front.png $Y/vest_back.png $Y/sprite.png);; trousers) V="front outer back"; X=($Y/trousers.png $Y/sprite.png);; thigh) V="inner"; X=($P/references_repaint/trousers_front.png);;
    sash) V="front left back right"; X=($Y/sash.png $D/05_belt.png);; shoe) V="front outer back inner toe"; X=($D/05_boots.png $Y/sprite.png);; arm) V="front outer back inner"; X=($D/01_front.png);; hand) V="back palm thumb little"; X=($D/01_front.png);;
    glove) V="back palm thumb little"; X=($Y/glove.png);; face) V="front left right back"; X=($H/front.png $H/left.png $H/right.png);; hair) V="back left right front low"; X=($H/back.png $H/left.png $H/front.png);;
    scarf) V="front left back right top"; X=($H/front.png $H/left.png $H/back.png);; quiver) V="outer front inner back"; X=($D/quiver_reference.png $Y/sprite.png);;
esac
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done; for x in "${X[@]}"; do I+=(-i "$x"); done
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m416_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order $V, then the style pictures. Produce one painted image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository. ${2:-}" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
