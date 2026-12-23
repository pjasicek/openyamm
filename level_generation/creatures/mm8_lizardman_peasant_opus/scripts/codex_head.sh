#!/usr/bin/env bash
# Head masters with Codex image generation (references_head/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_lizardman_peasant_opus
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm8_lizardman_peasant_opus/references_head/CODEX_BRIEF.md exactly. The attached images are its inputs in the order it lists. Produce the images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_head.md -i $P/review/inputs/native_stand.png -i $P/references_hd/00_three_quarter_clean.png -i $P/references_hd/01_front_clean.png -i $P/references_hd/03_left_clean.png -i $P/references_hd/02_back_clean.png < /dev/null > $P/work/logs/codex_head.log 2>&1
