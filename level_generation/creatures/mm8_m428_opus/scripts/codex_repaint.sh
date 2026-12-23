#!/usr/bin/env bash
# codex_repaint.sh <set> : paint the four renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m428_opus; s=$1; I=(); export TMPDIR=$P/work/tmp
for v in front left back right; do I+=(-i $P/work/repaint/${s}_$v.png); done
case $s in skin|hairf) I+=(-i $P/references_head/00_front.png);; hairb) I+=(-i $P/references_head/03_back.png);; *) I+=(-i $P/references_hd/01_front.png);; esac
m=; case $s in handl|handr) m=skin_front.png;; skirt|under|sleeves) m=bodice_front.png;; hairb) m=hairf_front.png;; esac
[[ $m && -f $P/references_repaint/$m ]] && I+=(-i $P/references_repaint/$m)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm8_m428_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its inputs in the order front, left, back, right, then the design image, then (if attached) the already painted ${m:-reference} whose materials and colours must be matched. Produce the four images with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
