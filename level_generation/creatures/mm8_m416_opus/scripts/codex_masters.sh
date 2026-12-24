#!/usr/bin/env bash
# the two design pictures the masters lack (references_hd/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; H=$P/references_hd
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1500 codex exec "Follow level_generation/creatures/mm8_m416_opus/references_hd/CODEX_BRIEF.md exactly. Attached, in this order: 01_front.png, 03_left.png, native_boots.png, native_belt.png, quiver_reference.png. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_masters.md -i $H/01_front.png -i $H/03_left.png -i $H/native_boots.png -i $H/native_belt.png -i $H/quiver_reference.png < /dev/null > $P/work/logs/codex_masters.log 2>&1
