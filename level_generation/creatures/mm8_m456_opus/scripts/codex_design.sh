#!/usr/bin/env bash
# New design references from the native sprite (references_design/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m456_opus; export TMPDIR=$P/work/tmp
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm8_m456_opus/references_design/CODEX_BRIEF.md exactly. Produce its four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_design.md -i $P/references_hd/01_front.png -i $R/level_generation/creatures/mm8_m456_claude/references_head/01_front.png -i $P/review/lead_native/m456_stand.png -i $P/review/native_stand.png < /dev/null > $P/work/logs/codex_design.log 2>&1
echo "codex $?"; ls -la $P/references_design
