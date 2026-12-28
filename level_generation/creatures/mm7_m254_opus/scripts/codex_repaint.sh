#!/usr/bin/env bash
# codex_repaint.sh <set> [view ...]: paint the renders of one set (references_repaint/CODEX_BRIEF.md); with views only those again
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m254_opus; s=$1; shift; I=(); X=; export TMPDIR=$P/work/tmp
if [[ $# -gt 0 ]]; then V="$*"; X=" Only these views: $V (the other views of the set in references_repaint/ are done; look at ${s}_front.png there as the material reference)."; else V=; for v in front left back right top under; do [[ -f $P/work/repaint/${s}_$v.png ]] && V+="$v "; done; fi
for v in $V; do I+=(-i $P/work/repaint/${s}_$v.png); done
case $s in face|crown|beard|headcloth|collar) I+=(-i $P/work/ref/sprite_head.png -i $P/../mm7_m254_claude/references_head/01_front.png);; *) I+=(-i $P/work/ref/sprite_body.png -i $P/../mm7_m254_claude/references_hd/01_front.png);; esac
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 2400 codex exec "Follow the brief in level_generation/creatures/mm7_m254_opus/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its renders in the order: $V, then the original sprite, then the design picture.$X Produce one painted image per render with your built-in image generation tool and save them as specified. Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/logs/codex_$s.md "${I[@]}" < /dev/null > $P/work/logs/codex_$s.log 2>&1
c=$?; echo "== codex $s -> $c"; ls $P/references_repaint/${s}_*.png; exit $c
