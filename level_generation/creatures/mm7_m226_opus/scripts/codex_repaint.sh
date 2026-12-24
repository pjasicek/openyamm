#!/usr/bin/env bash
# codex_repaint.sh <set> : paint the four renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m226_opus; s=$1; I=(); export TMPDIR=$P/work/tmp
for v in front left back right; do I+=(-i $P/work/repaint/${s}_$v.png); done
case $s in face|handl|handr|cowl) I+=(-i $P/../mm7_m226_claude/references_head/00_front.png);; tail) I+=(-i $P/../mm7_m226_claude/references_head/03_back.png);; sword|grip) I+=(-i $P/../mm7_m226_claude/references_hd/falchion.png);; *) I+=(-i $P/../mm7_m226_claude/references_hd/01_front.png);; esac
[[ $s != face && -f $P/references_repaint/face_front.png ]] && case $s in handl|handr) I+=(-i $P/references_repaint/face_front.png);; esac
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m226_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the design image, then (if attached) the already painted face_front.png whose skin and hair colour must be matched. Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
