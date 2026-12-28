#!/usr/bin/env bash
# codex_edit.sh <file stem> <what to change>: one painted picture changed in one place, everything else kept
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m440_astra; s=$1; export TMPDIR=$P/work/t/tmp
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1200 codex exec "Edit the first attached picture (level_generation/creatures/mm8_m440_astra/references_repaint/$s.png) with your built-in image generation tool and save the result over that file, same size. The second picture is the original game sprite, for orientation. Change ONLY this: $2 Everything else stays exactly as it is: outline, position, size, colours, light, every wrinkle, and the flat blue ground. Compare the result with the original before saving; if the outline moved, repeat once. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/t/logs/edit_$s.md -i $P/references_repaint/$s.png -i $P/references_repaint/design.png < /dev/null > $P/work/t/logs/edit_$s.log 2>&1
echo "== edit $s -> $?"
