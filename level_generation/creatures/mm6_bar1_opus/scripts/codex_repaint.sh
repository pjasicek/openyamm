#!/usr/bin/env bash
# codex_repaint.sh <set> [extra words]: the picture model paints over the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm6_bar1_opus; s=$1; I=(); export TMPDIR=$P/work/tmp; V=${D:-$P/work/frozen}/views
o=$(python3 -c "import json,sys; print(' '.join(json.load(open(sys.argv[1]))['views']))" $V/views_$s.json); for v in $o; do I+=(-i $V/${s}_$v.png); done
case $s in face|hair) M=$C/mm6_bar1_claude/references_head/00_front.png;; *) M=$C/mm6_bar1_claude/references_hd/01_front.png;; esac; I+=(-i $P/references_repaint/native_b.png -i $M)
$C/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm6_bar1_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its renders in the order: $o; then the original game sprites enlarged, then the painted design. Produce one image for each render with your built-in image generation tool and save them as level_generation/creatures/mm6_bar1_opus/references_repaint/${s}_<view>.png. Touch nothing else in the repository. $2" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png
