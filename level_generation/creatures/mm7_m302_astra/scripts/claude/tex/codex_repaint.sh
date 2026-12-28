#!/usr/bin/env bash
# codex_repaint.sh <set> ...: paints the four renders of each set (references_repaint/claude/CODEX_BRIEF.md), the sets side by side, through the shared Codex slots
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m302_astra; X=$P/work/tex; export TMPDIR=$X/tmp
one() { s=$1; I=(); for v in front left back right; do I+=(-i $X/repaint/${s}_$v.png); done; I+=(-i $P/references_repaint/claude/design.jpg)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m302_astra/references_repaint/claude/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the sprite sheet. ${NOTE:-} Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $X/logs/codex_$s.md "${I[@]}" < /dev/null > $X/logs/codex_$s.log 2>&1
echo "== codex $s -> $?"; ls $P/references_repaint/claude/${s}_*.png; }
for s in "$@"; do one "$s" & sleep 2; done; wait
