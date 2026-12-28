#!/usr/bin/env bash
# codex_set.sh <set>: paint the renders of one set over (references_repaint/CODEX_BRIEF.md), the first view first
R=/home/pjasicek/github/OpenYAMM;P=$R/level_generation/creatures/mm7_m430_astra;s=$1;I=();export TMPDIR=$P/work/tmp
V=$(cd $P/claude && python3 -B -c "import sets;print(*sets.SETS['$s']['views'])");for v in $V;do I+=(-i $P/work/claude/paint/${s}_$v.png);done
case $s in face|neck|hair) X=$P/review/lead_native/head.png;; *) X=$P/review/lead_native/stand.png;; esac;I+=(-i $X)
$R/level_generation/creatures/claude_shared/codex_slot.sh timeout 1700 codex exec "Follow the brief in level_generation/creatures/mm7_m430_astra/references_repaint/CODEX_BRIEF.md exactly, set '$s' only. The attached images are its renders in the order: $V; the last image shows the original creature from five sides. Every render gets its own picture: paint the first view first and give it as a reference to the others. Produce one image per render with your built-in image generation tool in edit mode and save them as specified (${s}_<view>.png in references_repaint). Touch nothing else in the repository." \
  -c model_reasoning_effort=medium -C $R -s workspace-write --add-dir ~/.codex/generated_images -o $P/work/claude/paint/codex_$s.md "${I[@]}" < /dev/null > $P/work/claude/paint/codex_$s.log 2>&1
c=$?;echo "== codex $s -> $c";ls $P/references_repaint/${s}_*.png 2>/dev/null | wc -l;exit $c
