#!/usr/bin/env bash
# HD masters from the native bitmaps (references_hd/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; I=()
for v in views head torso legs attack_hit; do I+=(-i $P/review/inputs/native_$v.png); done
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm6_lch_opus/references_hd/CODEX_BRIEF.md exactly. The attached images are the native sprites it names. Produce the seven images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_masters.md "${I[@]}" < /dev/null > $P/work/logs/codex_masters.log 2>&1
