#!/usr/bin/env bash
# codex_repaint.sh <set>: paint the renders of one set (references_repaint/CODEX_BRIEF.md)
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_lizardman_peasant_opus; export TMPDIR=$P/work/tmp; s=$1; I=(); O=
F=$P/work/repaint/${s}_sheet.png; [ $s = head ] && F="$P/work/repaint/head_front.png $P/work/repaint/head_left.png $P/work/repaint/head_back.png $P/work/repaint/head_top.png $P/work/repaint/head_under.png"
[ $s = cloth ] && F="$P/work/repaint/cloth_front.png $P/work/repaint/cloth_left.png $P/work/repaint/cloth_back.png $P/work/repaint/cloth_right.png"
[ $s = apron ] && F="$P/work/repaint/apron_front.png $P/work/repaint/apron_back.png"
for f in $F; do I+=(-i $f); O="$O $(basename $f)"; done
case $s in head|fin) I+=(-i $P/references_head/three_quarter.png);; *) I+=(-i $P/references_hd/00_three_quarter_clean.png);; esac
[ $s != head ] && [ -s $P/references_repaint/head_left.png ] && I+=(-i $P/references_repaint/head_left.png)
exec $R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm8_lizardman_peasant_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are, in this order:$O, then the style image(s): the design, and if there is one more, the already painted head whose skin you must match. Produce the painted images with your built-in image generation tool and save them as references_repaint/<same file name>. Touch nothing else in the repository, start no 3D program and no game." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
