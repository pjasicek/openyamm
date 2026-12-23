#!/usr/bin/env bash
# codex_repaint.sh cloth|sash|hand : paint the four renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; s=$1; I=()
for v in front left back right; do I+=(-i $P/work/repaint/${s}_$v.png); done
[ $s = cloth ] && I+=(-i $P/references_hd/01_front.png); [ $s = hand ] && I+=(-i $P/references_head/ref_front.png)
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1500 codex exec "Follow the brief in level_generation/creatures/mm8_m412_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right (plus the style image if the brief names one). Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
