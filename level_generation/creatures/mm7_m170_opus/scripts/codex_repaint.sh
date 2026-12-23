#!/usr/bin/env bash
# codex_repaint.sh <set> : paint the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m170_opus; s=$1; I=(); export TMPDIR=$P/work/tmp; V="front left back right"; [ $s = banner ] && V="front back"
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done
case $s in face|handl|handr) I+=(-i $P/references_head/00_three_quarter.png);; *) I+=(-i $P/review/inputs/native_zoom.png);; esac
[[ $s != face && -f $P/references_repaint/face_front.png ]] && case $s in handl|handr) I+=(-i $P/references_repaint/face_front.png);; esac
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m170_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order $V, then a style image, then (if attached) the already painted face_front.png whose skin colour must be matched. Produce the images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
