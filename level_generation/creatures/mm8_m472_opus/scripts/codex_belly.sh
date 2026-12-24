#!/usr/bin/env bash
# codex_belly.sh: the belly of the plate painted again (references_repaint/belly/BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m472_opus; export TMPDIR=$P/work/tmp; I=()
for v in front left right; do I+=(-i $P/work/belly/paint/plate_$v.png); done; for v in front left right; do I+=(-i $P/references_repaint/plate_$v.png); done; I+=(-i $P/review/inputs/zoom_trunk.png)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow level_generation/creatures/mm8_m472_opus/references_repaint/belly/BRIEF.md exactly. The attached images are its inputs in the order named there. Make the three pictures with your built-in image generation tool and save them in level_generation/creatures/mm8_m472_opus/references_repaint/belly/. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_belly.md "${I[@]}" < /dev/null > $P/work/logs/codex_belly.log 2>&1
echo "== codex belly -> $?"; ls -la $P/references_repaint/belly
