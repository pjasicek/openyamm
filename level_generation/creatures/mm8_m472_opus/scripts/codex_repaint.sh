#!/usr/bin/env bash
# codex_repaint.sh <set> : paint the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m472_opus; s=$1; I=(); export TMPDIR=$P/work/tmp; x=""
case $s in face) V="front left right";; hair) V="front left back right top";; handl|handr) V="back palm thumb little";; *) V="front left back right";; esac
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done; [[ $s == plate ]] && I+=(-i $P/references_hd/01_front.png) || I+=(-i $P/references_hd/07_head_three_quarter.png)
[[ $s == hand* || $s == hair ]] && for i in $(seq 120); do [[ -s $P/references_repaint/face_front.png ]] && break; sleep 10; done
[[ $s == hand* || $s == hair ]] && [[ -s $P/references_repaint/face_front.png ]] && { I+=(-i $P/references_repaint/face_front.png); x=", then the already painted face_front.png whose skin and hair colour must be matched"; }
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm8_m472_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order: $V, then the design image$x. Produce one painted image per input view ($V) with your built-in image generation tool and save them as references_repaint/${s}_<view>.png as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
