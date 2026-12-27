#!/usr/bin/env bash
# codex_repaint.sh <set> : paint the four renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/mm7_m174_opus; s=$1; I=(); export TMPDIR=$P/work/tmp
for v in front left back right; do I+=(-i $P/work/repaint/${s}_$v.png); done
case $s in face|rays|cap) M=$C/mm7_m174_claude/references_head/01_front.png;; *) M=$C/mm7_m174_claude/references_hd/01_front.png;; esac; I+=(-i $P/review/lead_native/zoom.png -i $M)
$C/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m174_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the original sprites, then the painted design. Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository. $2" \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
