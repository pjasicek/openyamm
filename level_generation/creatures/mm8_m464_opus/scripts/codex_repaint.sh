#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: paint the renders of one set (references_repaint/CODEX_BRIEF.md) in a shared Codex slot
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus; s=$1; I=(); Y=$P/references_repaint/style; H=$P/references_head; X=()
case $s in
    jacket) V="fl side back up"; X=($Y/jacket_front.png $Y/jacket_side.png $Y/jacket_back.png);; top) V="front side"; X=($Y/jacket_front.png);; sleeve) V="front outer back inner"; X=($Y/sleeve.png);;
    legs) V="front outer back"; X=($Y/trousers.png $Y/stripe_top.png $Y/stripe_low.png);; thigh) V="inner"; X=($P/references_repaint/legs_front.png);; sash) V="front side back"; X=($Y/sash.png);;
    boot) V="front outer back inner toe"; X=($Y/boot.png $Y/boot_front.png);; hand) V="back palm thumb little"; X=($Y/hand.png);; face) V="front left right"; X=($H/front.png $H/left.png $H/right.png);; hair) V="front left back right top"; X=($H/front.png $H/left.png $H/back.png);;
esac
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done; for x in "${X[@]}"; do I+=(-i "$x"); done
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m464_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order $V, then the style pictures. Produce one painted image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository. ${2:-}" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
